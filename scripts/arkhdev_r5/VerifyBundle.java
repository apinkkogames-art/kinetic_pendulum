import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;
import java.util.jar.*;

/** Independent random-access AND streaming diagnostics. Never modifies the AAB. */
class VerifyBundle {
  public static void main(String[] args) throws Exception {
    String expected=args[1].replace(":", "").toUpperCase(Locale.ROOT);
    int signed=0,manifestIndex=-1,index=0,streamSigned=0,streamUnsigned=0;
    Set<String> names=new HashSet<>();
    try(JarFile jar=new JarFile(args[0],true)) {
      var entries=jar.entries();
      while(entries.hasMoreElements()) {
        var entry=entries.nextElement();String name=entry.getName();
        if(name.equalsIgnoreCase("META-INF/MANIFEST.MF"))manifestIndex=index;
        index++;
        if(!names.add(name.toLowerCase(Locale.ROOT)))throw new SecurityException("Duplicate ZIP entry");
        if(name.startsWith("/")||name.contains("\\")||name.contains(":")||Arrays.asList(name.split("/")).contains(".."))throw new SecurityException("Unsafe path");
        if(entry.isDirectory())continue;
        try(var in=jar.getInputStream(entry)) {in.transferTo(OutputStream.nullOutputStream());}
        if(signatureMetadata(name))continue;
        var signers=entry.getCodeSigners();
        if(signers==null||signers.length!=1)throw new SecurityException("Unsigned/wrong signer count: "+name);
        var cert=(X509Certificate)signers[0].getSignerCertPath().getCertificates().get(0);
        cert.checkValidity(); cert.verify(cert.getPublicKey());
        String fingerprint=HexFormat.of().withUpperCase().formatHex(MessageDigest.getInstance("SHA-256").digest(cert.getEncoded()));
        if(!fingerprint.equals(expected))throw new SecurityException("Owner fingerprint mismatch");
        signed++;
      }
    }
    boolean streamManifest;
    try(var jar=new JarInputStream(Files.newInputStream(Path.of(args[0])),true)) {
      streamManifest=jar.getManifest()!=null;
      JarEntry entry;
      while((entry=jar.getNextJarEntry())!=null) {
        jar.transferTo(OutputStream.nullOutputStream());
        if(entry.isDirectory()||signatureMetadata(entry.getName()))continue;
        if(entry.getCodeSigners()!=null)streamSigned++;else streamUnsigned++;
      }
    }
    if(signed==0)throw new SecurityException("No signed payload");
    System.out.printf(Locale.ROOT,"{\"jarfile_all_payload_signed\":true,\"signed_payload_entries\":%d,\"certificate_sha256\":\"%s\",\"manifest_entry_index\":%d,\"total_entries\":%d,\"jarinputstream_manifest_available\":%s,\"stream_signed_payload\":%d,\"stream_unverified_payload\":%d,\"duplicate_path_check\":true}%n",signed,expected,manifestIndex,index,streamManifest,streamSigned,streamUnsigned);
  }
  static boolean signatureMetadata(String name) {
    String u=name.toUpperCase(Locale.ROOT);
    return u.startsWith("META-INF/")&&(u.equals("META-INF/MANIFEST.MF")||u.endsWith(".SF")||u.endsWith(".RSA")||u.endsWith(".DSA")||u.endsWith(".EC"));
  }
}
