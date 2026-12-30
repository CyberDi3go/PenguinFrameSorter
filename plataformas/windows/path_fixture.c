/* SPDX-License-Identifier: GPL-3.0-or-later
 * Only literal test data. No path is passed to the OS.
 */
#include "local_path.h"
#include <assert.h>
#include <stdio.h>

#define UNITS(a) (sizeof(a)/sizeof((a)[0]))
#define PATH_IS(a,ok) do { assert(tl_drive_path((a),UNITS(a)-1)==(ok)); paths++; } while(0)
#define MAP_IS(a,ok) do { assert(tl_disk_mapping((a),UNITS(a))==(ok)); mappings++; } while(0)

int main(void) {
    unsigned paths=0,mappings=0;
    PATH_IS(u"C:\\Windows\\System32",1);
    PATH_IS(u"D:\\Ensayo 01\\PenguinFrameSorterLab.exe",1);
    PATH_IS(u"e:\\\u00c1lbum\\\U0001f4f7.jpg",1);
    PATH_IS(u"F:\\.oculta\\nulidad",1);
    PATH_IS(u"G:\\.prueba\\COM10.txt",1);
    PATH_IS(u"H:\\a..b\\..c",1);
    PATH_IS(u"",0);
    PATH_IS(u"C:\\",0);
    PATH_IS(u"C:relativo",0);
    PATH_IS(u"9:\\unidad",0);
    PATH_IS(u"C:\\.\\otro",0);
    PATH_IS(u"C:\\sub\\..\\otro",0);
    PATH_IS(u"C:\\prueba\\\\siguiente",0);
    PATH_IS(u"C:\\prueba\\",0);
    PATH_IS(u"C:\\archivo\\con.",0);
    PATH_IS(u"C:\\archivo\\NUL .jpg",0);
    PATH_IS(u"C:\\LPT\u00b9.TXT",0);
    PATH_IS(u"C:\\com\u00b2.prueba",0);
    PATH_IS(u"C:\\CONOUT$",0);
    PATH_IS(u"C:\\CONIN$.txt",0);
    PATH_IS(u"C:\\AUX\\archivo",0);
    PATH_IS(u"C:\\Com1.test",0);
    PATH_IS(u"C:\\lPt9",0);
    PATH_IS(u"C:\\fin ",0);
    PATH_IS(u"C:\\fin.",0);
    PATH_IS(u"C:\\prueba:flujo",0);
    PATH_IS(u"C:\\prueba::$DATA",0);
    PATH_IS(u"C:\\una/otra",0);
    PATH_IS(u"C:\\prueba|otra",0);
    PATH_IS(u"C:\\prueba\"otra",0);
    PATH_IS(u"C:\\prueba<otra>",0);
    PATH_IS(u"C:\\prueba\u202eabc",0);
    PATH_IS(u"C:\\*.*",0);
    PATH_IS(u"C:\\a?b",0);
    PATH_IS(u"C:\\f\0in",0);
    PATH_IS(u"C:\\f\nin",0);
    PATH_IS(u"\\\\servidor\\carpeta",0);
    PATH_IS(u"\\\\?\\UNC\\servidor\\carpeta",0);
    PATH_IS(u"\\\\?\\C:\\archivo",0);
    PATH_IS(u"\\\\.\\PhysicalDrive0",0);
    PATH_IS(u"\\Device\\HarddiskVolume1\\carpeta",0);
    MAP_IS(u"\\Device\\HarddiskVolume1\0",1);
    MAP_IS(u"\\Device\\HarddiskVolume142\0",1);
    MAP_IS(u"\\Device\\HarddiskVolume2",0);
    MAP_IS(u"\\Device\\HarddiskVolume\0",0);
    MAP_IS(u"\\Device\\HarddiskVolume2\0\\Device\\HarddiskVolume4\0",0);
    MAP_IS(u"\\Device\\HarddiskVolumeShadowCopy2\0",0);
    MAP_IS(u"\\Device\\Mup\\recurso\0",0);
    MAP_IS(u"\\Device\\LanmanRedirector\\recurso\0",0);
    MAP_IS(u"\\??\\C:\\subcarpeta\0",0);
    MAP_IS(u"\\Device\\HarddiskVolume1\\subcarpeta\0",0);
    uint16_t component[256];
    for(size_t i=0;i<UNITS(component);i++) component[i]='a';
    assert(tl_component(component,255) && !tl_component(component,256));
    component[0]=0xd800;
    assert(!tl_component(component,1) && !tl_component(component,2));
    component[0]=0xdc00;
    assert(!tl_component(component,1));
    assert(!tl_drive_path(NULL,0) && !tl_disk_mapping(NULL,1));
    assert(!tl_drive_path(component,32768) && !tl_disk_mapping(component,32769));
    printf("Rutas UTF-16 %u, destinos de unidad %u, límites y pares sustitutos correctos.\n",
           paths,mappings);
    return 0;
}
