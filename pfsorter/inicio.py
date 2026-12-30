"""Único punto de entrada invocado tras el cotejo del lanzador."""
import os
import sys
nucleo=os.environ["PFSORTER_BASE"]+"/nucleo"
os.environ["PFSORTER_NATIVE"]=nucleo+"/lib"
sys.path[:]=[nucleo+"/app",nucleo+"/lib/python3.13",nucleo+"/lib/python3.13/lib-dynload",
             nucleo+"/lib/python3.13/site-packages"]
from control import ejecutar
ejecutar()
