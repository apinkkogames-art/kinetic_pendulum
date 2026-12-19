import java.nio.file.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;
import java.util.jar.*;

/** Read every bundle payload and pin its signer to the owner's public certificate fingerprint. */
class VerifyLocalBundleSignature {
    public static void main(String[] args) throws Exception {
        if (args.length != 2 || !args[1].matches("[0-9A-Fa-f]{64}"))
            throw new IllegalArgumentException("Bundle path and public SHA-256 certificate fingerprint required");
        String expected = args[1].toUpperCase(Locale.ROOT);
        int count = 0;
        Set<String> names = new HashSet<>();
        try (JarFile jar = new JarFile(args[0], true)) {
            var entries = jar.entries();
            while (entries.hasMoreElements()) {
                var entry = entries.nextElement();
                String name = entry.getName();
                if (!names.add(name.toLowerCase(Locale.ROOT))) throw new SecurityException("Duplicate entry");
                if (name.startsWith("/") || name.contains("\\") || name.contains(":") || Arrays.asList(name.split("/")).contains(".."))
                    throw new SecurityException("Unsafe entry path");
                if (entry.isDirectory()) continue;
                try (var input = jar.getInputStream(entry)) { input.transferTo(java.io.OutputStream.nullOutputStream()); }
                String upper = name.toUpperCase(Locale.ROOT);
                if (upper.startsWith("META-INF/") && (upper.equals("META-INF/MANIFEST.MF") || upper.endsWith(".SF") || upper.endsWith(".RSA") || upper.endsWith(".DSA") || upper.endsWith(".EC"))) continue;
                var signers = entry.getCodeSigners();
                if (signers == null || signers.length != 1) throw new SecurityException("Unsigned or unexpected signer: " + name);
                var certificate = (X509Certificate) signers[0].getSignerCertPath().getCertificates().get(0);
                certificate.checkValidity();
                String actual = HexFormat.of().withUpperCase().formatHex(MessageDigest.getInstance("SHA-256").digest(certificate.getEncoded()));
                if (!actual.equals(expected)) throw new SecurityException("Owner certificate mismatch");
                count++;
            }
        }
        if (count == 0) throw new SecurityException("No verified payload");
        System.out.println("{\"all_payload_entries_signed\":true,\"signed_payload_entries\":"+count+",\"certificate_sha256\":\""+expected+"\",\"duplicate_and_path_check\":true}");
    }
}
