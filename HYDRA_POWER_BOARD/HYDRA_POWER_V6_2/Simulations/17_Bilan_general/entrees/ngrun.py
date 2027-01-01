
import ctypes,sys,os
L=ctypes.CDLL('libngspice.so.0');log=[]
CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_void_p)
EX=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_int,ctypes.c_bool,ctypes.c_bool,ctypes.c_int,ctypes.c_void_p)
p=CB(lambda s,i,u:(log.append(s.decode(errors='replace')),0)[1]);e=EX(lambda *a:0)
L.ngSpice_Init(p,None,e,None,None,None,None)
L.ngSpice_Command(('source '+sys.argv[1]).encode())
print('\n'.join(log[-60:]))
sys.stdout.flush(); os._exit(0)
