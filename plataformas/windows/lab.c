/* SPDX-License-Identifier: GPL-3.0-or-later
 * Windows isolation experiment. NOT a port of the desktop organizer.
 * No folder argument, user content, network capability or AppContainer profile.
 * Source only. Validate on a disposable offline Windows machine before further work.
 *
 * Prueba de aislamiento para Windows. Nunca abre colecciones ni admite rutas.
 * Si faltan protecciones, termina. Solo para un sistema de pruebas sin red.
 */
#define WIN32_LEAN_AND_MEAN
#define WINVER 0x0A00
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <bcrypt.h>
#include <userenv.h>
#include "sample.h"
#include "local_path.h"

_Static_assert(sizeof(void *)==8, "Requires x86-64");
_Static_assert(sizeof(struct tl_sample)<=4096, "One page only");
#define N(a) (sizeof(a)/sizeof((a)[0]))
#define WAPI(fn) __typeof__(&fn)
#define IMPORT(lib,fn,var) do { \
    union { FARPROC raw; WAPI(fn) typed; } entry_={.raw=GetProcAddress((lib),#fn)}; \
    if(!entry_.raw) return 0; \
    (var)=entry_.typed; \
} while(0)

static WAPI(BCryptGenRandom) random_bytes;
static WAPI(BCryptOpenAlgorithmProvider) open_hash;
static WAPI(BCryptHash) compute_hash;
static WAPI(BCryptCloseAlgorithmProvider) close_hash;
static WAPI(DeriveAppContainerSidFromAppContainerName) derive_sid;
static BCRYPT_ALG_HANDLE sha256;
static const WCHAR prefix[]=L"PenguinFrameSorterLab.exe ";
static const WCHAR digits[]=L"0123456789abcdef";

static int system_libraries(int parent) {
    HMODULE b=LoadLibraryExW(L"bcrypt.dll",NULL,LOAD_LIBRARY_SEARCH_SYSTEM32);
    if(!b) return 0;
    if(parent) {
        HMODULE u=LoadLibraryExW(L"userenv.dll",NULL,LOAD_LIBRARY_SEARCH_SYSTEM32);
        if(!u) return 0;
        IMPORT(u,DeriveAppContainerSidFromAppContainerName,derive_sid);
        IMPORT(b,BCryptGenRandom,random_bytes);
    } else {
        IMPORT(b,BCryptOpenAlgorithmProvider,open_hash);
        IMPORT(b,BCryptHash,compute_hash);
        IMPORT(b,BCryptCloseAlgorithmProvider,close_hash);
    }
    return 1;
}

static int digest(const uint8_t *p,uint32_t n,uint8_t *out) {
    return sha256 && !compute_hash(sha256,NULL,0,(PUCHAR)p,n,out,TL_HASH);
}

static int restricted(HANDLE process,PSID expected) {
    BOOL in_job=FALSE;
    if(!IsProcessInJob(process,NULL,&in_job) || !in_job) return 0;
    HANDLE token=NULL;
    int success=0;
    DWORD size=0,app=0,lpac=0;
    TOKEN_ELEVATION elevation={0};
    union { TOKEN_APPCONTAINER_INFORMATION data; BYTE bytes[512]; } sid;
    union { TOKEN_GROUPS data; BYTE bytes[1024]; } caps;
    PROCESS_MITIGATION_DYNAMIC_CODE_POLICY code={0};
    PROCESS_MITIGATION_SYSTEM_CALL_DISABLE_POLICY gui={0};
    PROCESS_MITIGATION_CHILD_PROCESS_POLICY child={0};
    if(!OpenProcessToken(process,TOKEN_QUERY,&token)) return 0;
    success=GetTokenInformation(token,TokenIsAppContainer,&app,sizeof(app),&size) && app &&
        GetTokenInformation(token,TokenIsLessPrivilegedAppContainer,&lpac,sizeof(lpac),&size) && lpac &&
        GetTokenInformation(token,TokenElevation,&elevation,sizeof(elevation),&size) && !elevation.TokenIsElevated &&
        GetTokenInformation(token,TokenCapabilities,&caps,sizeof(caps),&size) && !caps.data.GroupCount &&
        GetTokenInformation(token,TokenAppContainerSid,&sid,sizeof(sid),&size) &&
        sid.data.TokenAppContainer && IsValidSid(sid.data.TokenAppContainer) &&
        (!expected || EqualSid(expected,sid.data.TokenAppContainer)) &&
        GetProcessMitigationPolicy(process,ProcessDynamicCodePolicy,&code,sizeof(code)) &&
        code.ProhibitDynamicCode && !code.AllowThreadOptOut &&
        GetProcessMitigationPolicy(process,ProcessSystemCallDisablePolicy,&gui,sizeof(gui)) && gui.DisallowWin32kSystemCalls &&
        GetProcessMitigationPolicy(process,ProcessChildProcessPolicy,&child,sizeof(child)) && child.NoChildProcessCreation;
    CloseHandle(token);
    return success;
}

static HANDLE read_argument(void) {
    const WCHAR *p=GetCommandLineW();
    if(!p) return NULL;
    for(size_t i=0;i<N(prefix)-1;i++) if(*p++!=prefix[i]) return NULL;
    uintptr_t n=0;
    for(size_t i=0;i<16;i++) {
        unsigned int j=0;
        while(j<16 && digits[j]!=*p) j++;
        if(j==16) return NULL;
        n=(n<<4)|j;
        p++;
    }
    return *p || n<4 || n>UINT32_MAX ? NULL : (HANDLE)n;
}

static DWORD worker(void) {
    if(!restricted(GetCurrentProcess(),NULL) || !system_libraries(0)) return 31;
    HANDLE input=read_argument();
    if(!input) return 32;
    /* A write request on the synthetic section must fail before reading it. */
    void *write_view=MapViewOfFile(input,FILE_MAP_WRITE,0,0,sizeof(struct tl_sample));
    if(write_view || GetLastError()!=ERROR_ACCESS_DENIED) {
        if(write_view) UnmapViewOfFile(write_view);
        return 33;
    }
    const struct tl_sample *sample=MapViewOfFile(input,FILE_MAP_READ,0,0,sizeof(*sample));
    CloseHandle(input);
    if(!sample) return 34;
    MEMORY_BASIC_INFORMATION area;
    DWORD result=35;
    if(VirtualQuery(sample,&area,sizeof(area))==sizeof(area) && area.Protect==PAGE_READONLY &&
       area.Type==MEM_MAPPED && area.RegionSize>=sizeof(*sample) &&
       !open_hash(&sha256,BCRYPT_SHA256_ALGORITHM,MS_PRIMITIVE_PROVIDER,0)) {
        if(tl_count(sample,digest)==4) result=77;
        if(close_hash(sha256,0)) result=36;
        sha256=NULL;
    }
    if(!UnmapViewOfFile(sample)) return 37;
    return result;
}

static HANDLE fixture(void) {
    HANDLE source=CreateFileMappingW(INVALID_HANDLE_VALUE,NULL,PAGE_READWRITE,0,4096,NULL);
    if(!source) return NULL;
    HANDLE pass=NULL,me=GetCurrentProcess();
    struct tl_sample *a=MapViewOfFile(source,FILE_MAP_WRITE,0,0,sizeof(*a));
    if(a) {
        tl_generate(a);
        if(UnmapViewOfFile(a) && !DuplicateHandle(me,source,me,&pass,FILE_MAP_READ,TRUE,0))
            pass=NULL;
    }
    CloseHandle(source);
    return pass;
}

static int set_limits(HANDLE job) {
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION li={0};
    li.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE|JOB_OBJECT_LIMIT_ACTIVE_PROCESS|
                JOB_OBJECT_LIMIT_PROCESS_MEMORY|JOB_OBJECT_LIMIT_PROCESS_TIME|JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION;
    li.BasicLimitInformation.ActiveProcessLimit=1;
    li.BasicLimitInformation.PerProcessUserTimeLimit.QuadPart=50000000;
    li.ProcessMemoryLimit=96u*1024u*1024u;
    return SetInformationJobObject(job,JobObjectExtendedLimitInformation,&li,sizeof(li));
}

static PSID new_sid(void) {
    /* Derive a one-use SID without creating a profile, registry key or directory. */
    BYTE entropy[16];
    if(random_bytes(NULL,entropy,sizeof(entropy),BCRYPT_USE_SYSTEM_PREFERRED_RNG)) return NULL;
    WCHAR name[64]=L"PenguinFrameSorter.Test.";
    size_t i=N(L"PenguinFrameSorter.Test.")-1;
    for(size_t j=0;j<N(entropy);j++) {
        name[i++]=digits[entropy[j]>>4];
        name[i++]=digits[entropy[j]&15];
    }
    name[i]=0;
    PSID sid=NULL;
    if(FAILED(derive_sid(name,&sid))) return NULL;
    return sid;
}

static int fixed_path(const WCHAR *path,DWORD n,DWORD extent) {
    if(n>=extent || !tl_drive_path(path,n)) return 0;
    WCHAR name[]={path[0],L':',0};
    WCHAR target[512];
    DWORD count=QueryDosDeviceW(name,target,N(target));
    if(!tl_disk_mapping(target,count)) return 0;
    WCHAR drive[]={path[0],L':',L'\\',0};
    return GetDriveTypeW(drive)==DRIVE_FIXED;
}

static DWORD supervisor(void) {
    static WCHAR exe[32768],system_dir[MAX_PATH+1],environment[MAX_PATH+16]=L"SystemRoot=";
    if(!fixed_path(exe,GetModuleFileNameW(NULL,exe,N(exe)),N(exe))) return 10;
    UINT n=GetSystemDirectoryW(system_dir,MAX_PATH);
    if(!fixed_path(system_dir,n,MAX_PATH)) return 11;
    n=GetSystemWindowsDirectoryW(environment+N(L"SystemRoot=")-1,MAX_PATH);
    if(!fixed_path(environment+N(L"SystemRoot=")-1,n,MAX_PATH) || !system_libraries(1)) return 12;
    PSID sid=new_sid();
    if(!sid) return 13;
    DWORD result=14;
    SIZE_T length=0;
    int initialized=0;
    STARTUPINFOEXW si={0};
    PROCESS_INFORMATION process={0};
    HANDLE job=CreateJobObjectW(NULL,NULL);
    HANDLE input=fixture();
    if(!job || !input || !set_limits(job)) goto cleanup;
    SECURITY_CAPABILITIES security={0};
    security.AppContainerSid=sid;
    DWORD children=PROCESS_CREATION_CHILD_PROCESS_RESTRICTED;
    DWORD lpac=PROCESS_CREATION_ALL_APPLICATION_PACKAGES_OPT_OUT;
    DWORD64 mitigations=PROCESS_CREATION_MITIGATION_POLICY_WIN32K_SYSTEM_CALL_DISABLE_ALWAYS_ON|
                    PROCESS_CREATION_MITIGATION_POLICY_EXTENSION_POINT_DISABLE_ALWAYS_ON|
                    PROCESS_CREATION_MITIGATION_POLICY_PROHIBIT_DYNAMIC_CODE_ALWAYS_ON|
                    PROCESS_CREATION_MITIGATION_POLICY_BLOCK_NON_MICROSOFT_BINARIES_ALWAYS_ON|
                    PROCESS_CREATION_MITIGATION_POLICY_IMAGE_LOAD_NO_REMOTE_ALWAYS_ON|
                    PROCESS_CREATION_MITIGATION_POLICY_IMAGE_LOAD_NO_LOW_LABEL_ALWAYS_ON|
                    PROCESS_CREATION_MITIGATION_POLICY_IMAGE_LOAD_PREFER_SYSTEM32_ALWAYS_ON;
    result=15;
    if(InitializeProcThreadAttributeList(NULL,6,0,&length) || GetLastError()!=ERROR_INSUFFICIENT_BUFFER ||
       !length || length>65536) goto cleanup;
    si.StartupInfo.cb=sizeof(si);
    si.lpAttributeList=HeapAlloc(GetProcessHeap(),HEAP_ZERO_MEMORY,length);
    if(!si.lpAttributeList || !InitializeProcThreadAttributeList(si.lpAttributeList,6,0,&length)) goto cleanup;
    initialized=1;
    result=16;
#define ADD(name,value) if(!UpdateProcThreadAttribute(si.lpAttributeList,0,PROC_THREAD_ATTRIBUTE_##name, \
                                               &(value),sizeof(value),NULL,NULL)) goto cleanup
    ADD(SECURITY_CAPABILITIES,security);
    ADD(HANDLE_LIST,input);
    ADD(JOB_LIST,job);
    ADD(CHILD_PROCESS_POLICY,children);
    ADD(ALL_APPLICATION_PACKAGES_POLICY,lpac);
    ADD(MITIGATION_POLICY,mitigations);
#undef ADD
    WCHAR command[N(prefix)+16];
    for(size_t i=0;i<N(prefix)-1;i++) command[i]=prefix[i];
    for(unsigned int i=0;i<16;i++)
        command[N(prefix)-1+i]=digits[((uintptr_t)input>>(60u-4u*i))&15u];
    command[N(command)-1]=0;
    result=17;
    DWORD flags=CREATE_SUSPENDED|EXTENDED_STARTUPINFO_PRESENT|CREATE_UNICODE_ENVIRONMENT|CREATE_NO_WINDOW;
    if(!CreateProcessW(exe,command,NULL,NULL,TRUE,flags,environment,system_dir,&si.StartupInfo,&process))
        goto cleanup;
    BOOL member=FALSE;
    result=18;
    if(!IsProcessInJob(process.hProcess,job,&member) || !member || !restricted(process.hProcess,sid)) goto cleanup;
    result=19;
    if(ResumeThread(process.hThread)!=1) goto cleanup;
    result=20;
    if(WaitForSingleObject(process.hProcess,15000)!=WAIT_OBJECT_0) goto cleanup;
    DWORD code=0;
    result=21;
    if(!GetExitCodeProcess(process.hProcess,&code)) goto cleanup;
    result=code==77 ? 0 : (code>=31 && code<=37 ? code : 22);
cleanup:
    /* The kernel assigns the job atomically at process creation. The worker
       never inherits the job handle. Closing the last handle ends the job. */
    if(job) CloseHandle(job);
    if(process.hThread) CloseHandle(process.hThread);
    if(process.hProcess) CloseHandle(process.hProcess);
    if(initialized) DeleteProcThreadAttributeList(si.lpAttributeList);
    if(si.lpAttributeList) HeapFree(GetProcessHeap(),0,si.lpAttributeList);
    if(input) CloseHandle(input);
    FreeSid(sid);
    return result;
}

void lab_entry(void) {
    SetErrorMode(SEM_NOGPFAULTERRORBOX|SEM_FAILCRITICALERRORS|SEM_NOOPENFILEERRORBOX);
    if(!SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_SYSTEM32)) ExitProcess(1);
    HANDLE token=NULL;
    TOKEN_ELEVATION elevation={0};
    DWORD size=0,app=0;
    if(!OpenProcessToken(GetCurrentProcess(),TOKEN_QUERY,&token)) ExitProcess(2);
    int ok=GetTokenInformation(token,TokenElevation,&elevation,sizeof(elevation),&size) &&
           !elevation.TokenIsElevated &&
           GetTokenInformation(token,TokenIsAppContainer,&app,sizeof(app),&size);
    CloseHandle(token);
    if(!ok) ExitProcess(3);
    ExitProcess(app ? worker() : supervisor());
}
