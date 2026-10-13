// Export reproducible decompilation, function call sites, string references and assembly.
//@category Marbles
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import java.io.*;
public class ExportAnalysis extends GhidraScript {
 public void run() throws Exception {
  File out=new File(getScriptArgs()[0]);out.mkdirs(); File dc=new File(out,"decompiled");dc.mkdirs();
  DecompInterface di=new DecompInterface();di.openProgram(currentProgram);
  PrintWriter funcs=new PrintWriter(new File(out,"functions.tsv"));
  PrintWriter refs=new PrintWriter(new File(out,"references.tsv"));
  PrintWriter asm=new PrintWriter(new File(out,"disassembly.txt"));
  FunctionIterator it=currentProgram.getFunctionManager().getFunctions(true);
  while(it.hasNext()&&!monitor.isCancelled()){
   Function f=it.next();String addr=f.getEntryPoint().toString();
   funcs.println(addr+"\t"+f.getName()+"\t"+f.getBody().getNumAddresses()+"\t"+f.getSignature());
   if(f.getEntryPoint().getOffset()<0x401000L || f.getEntryPoint().getOffset()>=0x449000L)continue;
   DecompileResults r=di.decompileFunction(f,30,monitor);
   try(PrintWriter w=new PrintWriter(new File(dc,addr+".c"))){w.println("// Entry "+addr+"; Ghidra auto-analysis; types and names provisional");if(r.decompileCompleted())w.println(r.getDecompiledFunction().getC());else w.println("// ERROR "+r.getErrorMessage());}
   asm.println("\nFUNCTION "+addr+" "+f.getName());
   InstructionIterator ii=currentProgram.getListing().getInstructions(f.getBody(),true);
   while(ii.hasNext()) {Instruction i=ii.next();asm.println(i.getAddress()+"  "+i.toString());for(Reference ref:i.getReferencesFrom()){if(ref.getToAddress().isMemoryAddress())refs.println(addr+"\t"+i.getAddress()+"\t"+ref.getToAddress()+"\t"+ref.getReferenceType());}}
  }
  funcs.close();refs.close();asm.close();di.dispose();
 }
}
