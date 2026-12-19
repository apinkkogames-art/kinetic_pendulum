import java.nio.file.*;
import java.util.*;
import java.security.*;
import java.security.cert.X509Certificate;

/** Reads existing owner properties in memory. Never prints passwords or key material. */
class InspectSigning {
    public static void main(String[] args) throws Exception {
        Path props = Path.of(args[0]);
        Properties p = new Properties();
        try (var in = Files.newInputStream(props)) { p.load(in); }
        Path storePath = props.getParent().resolve("app").resolve(p.getProperty("storeFile")).normalize();
        KeyStore store = KeyStore.getInstance(storePath.toFile(), p.getProperty("storePassword").toCharArray());
        String alias = p.getProperty("keyAlias");
        if (!store.isKeyEntry(alias)) throw new SecurityException("Existing signing alias is not a private key");
        var key = store.getKey(alias, p.getProperty("keyPassword").toCharArray());
        var cert = (X509Certificate) store.getCertificate(alias);
        cert.checkValidity();
        String fp = HexFormat.of().withUpperCase().formatHex(MessageDigest.getInstance("SHA-256").digest(cert.getEncoded()));
        System.out.printf("{\"store_type\":\"%s\",\"algorithm\":\"%s\",\"certificate_sha256\":\"%s\",\"valid_until\":\"%s\",\"private_key_verified\":true}%n",
            store.getType(), key.getAlgorithm(), fp, cert.getNotAfter().toInstant());
    }
}
