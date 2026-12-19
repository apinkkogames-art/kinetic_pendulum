import java.nio.file.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;
import java.util.jar.*;

/** Verify every non-signature bundle entry, not merely the presence of META-INF. */
class VerifyBundleSignature {
    public static void main(String[] args) throws Exception {
        String expected = "0E90424C7C9BD44548EF35B81A3143F5FECB8AB6D4B9D88E6627EE2C1CC95562";
        int count = 0;
        Set<String> fingerprints = new TreeSet<>();
        Set<String> names = new HashSet<>();
        try (JarFile jar = new JarFile(args[0], true)) {
            var entries = jar.entries();
            while (entries.hasMoreElements()) {
                var entry = entries.nextElement();
                String name = entry.getName();
                if (!names.add(name.toLowerCase(Locale.ROOT))) throw new SecurityException("Duplicate entry");
                if (name.startsWith("/") || name.contains("\\") || Arrays.asList(name.split("/")).contains(".."))
                    throw new SecurityException("Unsafe entry path");
                if (entry.isDirectory()) continue;
                try (var input = jar.getInputStream(entry)) { input.transferTo(java.io.OutputStream.nullOutputStream()); }
                String upper = name.toUpperCase(Locale.ROOT);
                if (upper.startsWith("META-INF/") &&
                    (upper.equals("META-INF/MANIFEST.MF") || upper.endsWith(".SF") || upper.endsWith(".RSA") || upper.endsWith(".DSA") || upper.endsWith(".EC"))) continue;
                var signers = entry.getCodeSigners();
                if (signers == null || signers.length != 1) throw new SecurityException("Unsigned or unexpected signer: " + name);
                var cert = (X509Certificate) signers[0].getSignerCertPath().getCertificates().get(0);
                cert.checkValidity();
                String actual = HexFormat.of().withUpperCase().formatHex(MessageDigest.getInstance("SHA-256").digest(cert.getEncoded()));
                if (!actual.equals(expected)) throw new SecurityException("Upload certificate mismatch");
                fingerprints.add(actual);
                count++;
            }
        }
        if (count == 0 || fingerprints.size() != 1) throw new SecurityException("No verified payload");
        System.out.println("{\"all_payload_entries_signed\":true,\"signed_payload_entries\":" + count +
            ",\"certificate_sha256\":\"" + fingerprints.iterator().next() + "\",\"duplicate_and_path_check\":true}");
    }
}
