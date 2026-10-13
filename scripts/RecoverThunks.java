//@category Marbles
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
public class RecoverThunks extends GhidraScript {
 public void run() throws Exception {
  int n=0;
  for(long a=0x401000;a<0x402230;a++){
   Address addr=toAddr(a);
   if(getByte(addr)!=(byte)0xe9)continue;
   long dst=a+5+getInt(addr.add(1));
   if(dst<0x402100||dst>=0x449000)continue;
   Address target=toAddr(dst);
   if(getFunctionAt(target)==null){disassemble(target);if(createFunction(target,null)!=null)n++;}
   if(getFunctionAt(addr)==null){disassemble(addr);createFunction(addr,null);}
  }
  println("Recovered "+n+" target functions");
 }
}
