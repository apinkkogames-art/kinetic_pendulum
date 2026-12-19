import java.io.InputStream;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.cert.Certificate;
import java.util.HexFormat;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;

/** Offline verification of every AAB data entry against the public upload certificate. */
class VerifyAabSignatures {
    public static void main(String[] args) throws Exception {
        if(args.length!=2)throw new IllegalArgumentException("Expected AAB path and public certificate SHA256");
        String expected=args[1].replace(":","").toLowerCase(java.util.Locale.ROOT);
        int count=0;byte[] buffer=new byte[65536];
        try(JarFile jar=new JarFile(Path.of(args[0]).toFile(),true)) {
            var entries=jar.entries();
            while(entries.hasMoreElements()) {
                JarEntry entry=entries.nextElement();if(entry.isDirectory())continue;
                try(InputStream in=jar.getInputStream(entry)) { while(in.read(buffer)!=-1) {} }
                if(entry.getName().startsWith("META-INF/"))continue;
                Certificate[] certificates=entry.getCertificates();boolean match=false;
                if(certificates!=null)for(Certificate cert:certificates) {
                    String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(cert.getEncoded()));
                    if(sha.equals(expected))match=true;
                }
                if(!match)throw new SecurityException("Unsigned or unexpected signer on AAB data entry");
                count++;
            }
        }
        if(count==0)throw new SecurityException("Empty AAB data set");
        System.out.println("{\"status\":\"PASS_VERIFIED_EVERY_DATA_ENTRY\",\"signed_data_entries\":"+count+",\"certificate_sha256\":\""+expected+"\"}");
    }
}
