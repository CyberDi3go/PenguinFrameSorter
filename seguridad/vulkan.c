/* SPDX-License-Identifier: GPL-3.0-or-later
 * El proceso propietario de la cola tiene un solo cliente a la vez. Ante cualquier
 * fallo se termina ese proceso y el clasificador puede repetir el cálculo en CPU.
 */
#include <vulkan/vulkan.h>
#include "limites.h"
#include <string.h>
#ifdef LABORATORIO
#include <unistd.h>
#endif

typedef struct {
    VkBuffer objeto;
    VkDeviceMemory memoria;
    VkDeviceSize tam;
    void *mapa;
    const void *clave;
} Matriz;
static VkInstance instancia;
static enum { NUEVO, INICIANDO, LISTO, CERRADO } estado_gpu;
static VkPhysicalDevice gpu;
static VkDevice dispositivo;
static VkQueue cola;
static VkPhysicalDeviceMemoryProperties mem;
static VkPipeline tuberia;
static VkPipelineLayout forma;
static VkDescriptorSet entradas;
static VkDescriptorSetLayout enlaces;
static VkDescriptorPool reserva;
static VkShaderModule sombreador;
static VkCommandPool comandos;
static VkCommandBuffer cmd;
static VkFence lista;
static Matriz pesos[49],origen,resultado,carga;
static uint64_t usado;
static uint32_t cuenta;
#define BIEN(expr) do { if ((expr)!=VK_SUCCESS) return -1; } while(0)
#define COMPROBAR(expr) do { if (!(expr)) return -1; } while(0)
#define HOST (VK_MEMORY_PROPERTY_HOST_COHERENT_BIT|VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT)
#define TAM ((VkDeviceSize)50*3072*4)
#define WMAX ((VkDeviceSize)768*3072*4)

static int elegir(uint32_t pci,uint32_t menor) {
    VkApplicationInfo app={.sType=VK_STRUCTURE_TYPE_APPLICATION_INFO,
        .pApplicationName="PenguinFrameSorter",.apiVersion=VK_API_VERSION_1_1};
    VkInstanceCreateInfo ci={.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,.pApplicationInfo=&app};
    BIEN(vkCreateInstance(&ci,NULL,&instancia));
    VkPhysicalDevice tarjetas[4];
    uint32_t cuantos=4;
    BIEN(vkEnumeratePhysicalDevices(instancia,&cuantos,tarjetas));
    for(uint32_t i=0;i<cuantos;++i) {
        VkPhysicalDeviceDrmPropertiesEXT drm={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRM_PROPERTIES_EXT};
        VkPhysicalDeviceProperties2 p={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2,.pNext=&drm};
        vkGetPhysicalDeviceProperties2(tarjetas[i],&p);
        int coincide=p.properties.vendorID==0x1002 && p.properties.deviceID==pci &&
             drm.hasRender && drm.renderMajor==226 && drm.renderMinor==menor &&
             p.properties.deviceType==VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU;
#ifdef LABORATORIO
        if(!pci && p.properties.deviceType==VK_PHYSICAL_DEVICE_TYPE_CPU) coincide=1;
#endif
        if(!coincide || p.properties.limits.maxStorageBufferRange<WMAX ||
             p.properties.limits.maxComputeWorkGroupInvocations<256 ||
             p.properties.limits.maxComputeSharedMemorySize<5120) continue;
        gpu=tarjetas[i];
        break;
    }
    COMPROBAR(gpu);
    vkGetPhysicalDeviceMemoryProperties(gpu,&mem);
    uint32_t n=16,idx=UINT32_MAX;
    VkQueueFamilyProperties f[16];
    vkGetPhysicalDeviceQueueFamilyProperties(gpu,&n,f);
    for(uint32_t i=0;i<n;++i) {
        if(f[i].queueCount && (f[i].queueFlags&VK_QUEUE_COMPUTE_BIT)) {
            idx=i; break;
        }
    }
    COMPROBAR(idx!=UINT32_MAX);
    float prioridad=0.25f;
    VkDeviceQueueCreateInfo q={.sType=VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,
        .queueFamilyIndex=idx,.queueCount=1,.pQueuePriorities=&prioridad};
    VkDeviceCreateInfo c={.sType=VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,
        .queueCreateInfoCount=1,.pQueueCreateInfos=&q};
    BIEN(vkCreateDevice(gpu,&c,NULL,&dispositivo));
    vkGetDeviceQueue(dispositivo,idx,0,&cola);
    VkCommandPoolCreateInfo pool={.sType=VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,
            .queueFamilyIndex=idx,.flags=VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT};
    BIEN(vkCreateCommandPool(dispositivo,&pool,NULL,&comandos));
    VkCommandBufferAllocateInfo ac={.sType=VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,
        .commandPool=comandos,.level=VK_COMMAND_BUFFER_LEVEL_PRIMARY,.commandBufferCount=1};
    BIEN(vkAllocateCommandBuffers(dispositivo,&ac,&cmd));
    VkFenceCreateInfo nueva={.sType=VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};
    BIEN(vkCreateFence(dispositivo,&nueva,NULL,&lista));
    return 0;
}

static int memoria(Matriz *a,VkDeviceSize t,VkBufferUsageFlags uso,VkMemoryPropertyFlags criterios) {
    VkBufferCreateInfo b={.sType=VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,.size=t,
        .usage=uso,.sharingMode=VK_SHARING_MODE_EXCLUSIVE};
    BIEN(vkCreateBuffer(dispositivo,&b,NULL,&a->objeto));
    VkMemoryRequirements r;
    vkGetBufferMemoryRequirements(dispositivo,a->objeto,&r);
    uint32_t idx=UINT32_MAX;
    for(uint32_t i=0;i<mem.memoryTypeCount;++i) {
        VkMemoryPropertyFlags m=mem.memoryTypes[i].propertyFlags;
        if((r.memoryTypeBits&(1u<<i)) && (m&criterios)==criterios) {
            if(idx==UINT32_MAX) idx=i;
            if(criterios==HOST && (m&VK_MEMORY_PROPERTY_HOST_CACHED_BIT)) { idx=i; break; }
        }
    }
    COMPROBAR(idx!=UINT32_MAX && r.size>0 && r.size<=WMAX*2 &&
              usado+r.size<UINT64_C(512)*1024*1024);
    VkMemoryAllocateInfo d={.sType=VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,
                            .allocationSize=r.size,.memoryTypeIndex=idx};
    BIEN(vkAllocateMemory(dispositivo,&d,NULL,&a->memoria));
    BIEN(vkBindBufferMemory(dispositivo,a->objeto,a->memoria,0));
    if(criterios==HOST) BIEN(vkMapMemory(dispositivo,a->memoria,0,t,0,&a->mapa));
    a->tam=t;
    usado+=r.size;
    return 0;
}

int iniciar(const uint32_t *codigo,size_t n,uint32_t pci,uint32_t menor) {
    COMPROBAR(estado_gpu==NUEVO && n>32 && n%4==0 && n<65536);
    COMPROBAR(pf_tramo(codigo,n,n,_Alignof(uint32_t)) && codigo[0]==0x07230203);
    estado_gpu=INICIANDO;
    COMPROBAR(!elegir(pci,menor));
    VkShaderModuleCreateInfo sm={.sType=VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,.codeSize=n,.pCode=codigo};
    BIEN(vkCreateShaderModule(dispositivo,&sm,NULL,&sombreador));
    VkDescriptorSetLayoutBinding vinculos[3];
    for(uint32_t i=0;i<3;i++)
        vinculos[i]=(VkDescriptorSetLayoutBinding){.binding=i,.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            .descriptorCount=1,.stageFlags=VK_SHADER_STAGE_COMPUTE_BIT};
    VkDescriptorSetLayoutCreateInfo di={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,
        .bindingCount=3,.pBindings=vinculos};
    BIEN(vkCreateDescriptorSetLayout(dispositivo,&di,NULL,&enlaces));
    VkPushConstantRange rango={.stageFlags=VK_SHADER_STAGE_COMPUTE_BIT,.size=12};
    VkPipelineLayoutCreateInfo pl={.sType=VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,
        .setLayoutCount=1,.pSetLayouts=&enlaces,.pushConstantRangeCount=1,.pPushConstantRanges=&rango};
    BIEN(vkCreatePipelineLayout(dispositivo,&pl,NULL,&forma));
    VkComputePipelineCreateInfo pc={.sType=VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO,
        .stage={.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,
            .stage=VK_SHADER_STAGE_COMPUTE_BIT,.module=sombreador,.pName="main"},.layout=forma};
    BIEN(vkCreateComputePipelines(dispositivo,VK_NULL_HANDLE,1,&pc,NULL,&tuberia));
    VkDescriptorPoolSize tam={VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,3};
    VkDescriptorPoolCreateInfo pd={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO,
        .maxSets=1,.poolSizeCount=1,.pPoolSizes=&tam};
    BIEN(vkCreateDescriptorPool(dispositivo,&pd,NULL,&reserva));
    VkDescriptorSetAllocateInfo ad={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO,
        .descriptorPool=reserva,.descriptorSetCount=1,.pSetLayouts=&enlaces};
    BIEN(vkAllocateDescriptorSets(dispositivo,&ad,&entradas));
    COMPROBAR(!memoria(&origen,TAM,VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,HOST));
    COMPROBAR(!memoria(&resultado,TAM,VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,HOST));
    COMPROBAR(!memoria(&carga,WMAX,VK_BUFFER_USAGE_TRANSFER_SRC_BIT,HOST));
    estado_gpu=LISTO;
    return 0;
}

static int empezar(void) {
    BIEN(vkResetCommandBuffer(cmd,0));
    VkCommandBufferBeginInfo b={.sType=VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,
       .flags=VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT};
    BIEN(vkBeginCommandBuffer(cmd,&b));
    return 0;
}

static int completar(void) {
    BIEN(vkEndCommandBuffer(cmd));
    VkSubmitInfo s={.sType=VK_STRUCTURE_TYPE_SUBMIT_INFO,.commandBufferCount=1,.pCommandBuffers=&cmd};
    BIEN(vkResetFences(dispositivo,1,&lista));
    BIEN(vkQueueSubmit(cola,1,&s,lista));
    VkResult estado=vkWaitForFences(dispositivo,1,&lista,VK_TRUE,UINT64_C(4000000000));
#ifdef LABORATORIO
    /* A fixed signal only. Never log inputs, predictions or driver messages. */
    if(estado==VK_TIMEOUT) {
        static const char aviso[]="TIEMPO_VULKAN\n";
        const ssize_t enviados=write(3,aviso,sizeof(aviso)-1);
        (void)enviados;
    }
#endif
    BIEN(estado);
    return 0;
}

static int fijar(const float *w,size_t n,Matriz **p) {
    for(uint32_t i=0;i<cuenta;i++) {
        if(pesos[i].clave==w) {
            COMPROBAR(pesos[i].tam==n);
            *p=pesos+i;
            return 0;
        }
    }
    COMPROBAR(cuenta<49 && n<=carga.tam);
    Matriz *a=&pesos[cuenta++];
    COMPROBAR(!memoria(a,n,VK_BUFFER_USAGE_STORAGE_BUFFER_BIT|VK_BUFFER_USAGE_TRANSFER_DST_BIT,
               VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT));
    memcpy(carga.mapa,w,n);
    COMPROBAR(!empezar());
    VkBufferCopy copia={.size=n};
    vkCmdCopyBuffer(cmd,carga.objeto,a->objeto,1,&copia);
    VkMemoryBarrier lectura={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,
        .srcAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT,.dstAccessMask=VK_ACCESS_SHADER_READ_BIT};
    vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,0,1,&lectura,0,NULL,0,NULL);
    COMPROBAR(!completar());
    a->clave=w;
    *p=a;
    return 0;
}

uint64_t ocupado(void) { return usado; }

/* La matriz w es inmutable y vive toda la sesión. Ni el índice de los pesos
   ni las dimensiones proceden de una imagen o de un fichero externo. */
int pf_multiplicar_v2(const void *x,size_t nx,const void *w,size_t nw,void *y,size_t ny,
                      uint32_t m,uint32_t k,uint32_t n) {
    COMPROBAR(pf_matrices(x,nx,w,nw,y,ny,m,k,n));
    COMPROBAR(estado_gpu==LISTO && m<=50 && n<=3072 && n%4==0 && k<=3072 && k%16==0);
    Matriz *a;
    COMPROBAR(!fijar(w,nw,&a));
    size_t tx=nx,ty=ny;
    COMPROBAR(tx<=origen.tam && ty<=resultado.tam);
    memcpy(origen.mapa,x,tx);
    VkDescriptorBufferInfo datos[]={{origen.objeto,0,tx},{a->objeto,0,a->tam},{resultado.objeto,0,ty}};
    VkWriteDescriptorSet d[3];
    for(uint32_t i=0;i<3;i++) {
        d[i]=(VkWriteDescriptorSet){.sType=VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,
              .dstSet=entradas,.dstBinding=i,.descriptorCount=1,
              .descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.pBufferInfo=&datos[i]};
    }
    vkUpdateDescriptorSets(dispositivo,3,d,0,NULL);
    COMPROBAR(!empezar());
    vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,tuberia);
    vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,forma,0,1,&entradas,0,NULL);
    uint32_t dimensiones[]={m,k,n/4};
    vkCmdPushConstants(cmd,forma,VK_SHADER_STAGE_COMPUTE_BIT,0,12,dimensiones);
    vkCmdDispatch(cmd,(n+63)/64,(m+15)/16,1);
    VkMemoryBarrier salida={.sType=VK_STRUCTURE_TYPE_MEMORY_BARRIER,
        .srcAccessMask=VK_ACCESS_SHADER_WRITE_BIT,.dstAccessMask=VK_ACCESS_HOST_READ_BIT};
    vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&salida,0,NULL,0,NULL);
    COMPROBAR(!completar());
    memcpy(y,resultado.mapa,ty);
    memset(origen.mapa,0,tx);
    memset(resultado.mapa,0,ty);
    return 0;
}

static void soltar(Matriz *a) {
    if(a->mapa) vkUnmapMemory(dispositivo,a->memoria);
    vkDestroyBuffer(dispositivo,a->objeto,NULL);
    vkFreeMemory(dispositivo,a->memoria,NULL);
}

void liberar(void) {
    if(estado_gpu==NUEVO || estado_gpu==CERRADO) return;
    estado_gpu=CERRADO;
    if(dispositivo) {
        if(vkDeviceWaitIdle(dispositivo)!=VK_SUCCESS) return;
        vkDestroyFence(dispositivo,lista,NULL);
        vkDestroyCommandPool(dispositivo,comandos,NULL);
        vkDestroyDescriptorPool(dispositivo,reserva,NULL);
        vkDestroyPipeline(dispositivo,tuberia,NULL);
        vkDestroyShaderModule(dispositivo,sombreador,NULL);
        vkDestroyPipelineLayout(dispositivo,forma,NULL);
        vkDestroyDescriptorSetLayout(dispositivo,enlaces,NULL);
        for(uint32_t i=0;i<cuenta;++i) soltar(&pesos[i]);
        soltar(&origen); soltar(&resultado); soltar(&carga);
        vkDestroyDevice(dispositivo,NULL);
    }
    if(instancia) vkDestroyInstance(instancia,NULL);
}
