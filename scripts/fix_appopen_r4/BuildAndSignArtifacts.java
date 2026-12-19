import java.nio.file.*;
import java.util.*;
import java.security.MessageDigest;
import com.android.tools.build.bundletool.commands.BuildApksCommand;
import com.android.tools.build.bundletool.model.SigningConfiguration;
import com.android.tools.build.bundletool.model.Password;
import com.android.apksig.ApkSigner;

/** Read original credentials in memory only; never put passwords on argv or disk. */
class BuildAndSignArtifacts {
    public static void main(String[] args) throws Exception {
        try {
            Properties p=new Properties();Path props=Path.of(args[1]);
            try(var stream=Files.newInputStream(props)) {p.load(stream);}
            Path key=props.getParent().resolve("app").resolve(p.getProperty("storeFile")).toRealPath();
            if(!key.equals(Path.of("D:/flutter_project/mlb_guide/android/app/upload-keystore.jks").toRealPath()))throw new SecurityException();
            var signing=SigningConfiguration.extractFromKeystore(key,p.getProperty("keyAlias"),
                Optional.of(Password.createFromStringValue("pass:"+p.getProperty("storePassword"))),
                Optional.of(Password.createFromStringValue("pass:"+p.getProperty("keyPassword"))));
            var config=signing.getSignerConfig();
            String fp=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(config.getCertificates().get(0).getEncoded()));
            if(!fp.equals("52819e58489fe24933eab1655c905a9b4777635f72b4d7fc2b37b032c9ef27a3"))throw new SecurityException();
            if(args[0].equals("bundle")) {
                BuildApksCommand.builder().setBundlePath(Path.of(args[2])).setOutputFile(Path.of(args[3]))
                    .setApkBuildMode(BuildApksCommand.ApkBuildMode.UNIVERSAL).setOverwriteOutput(true)
                    .setSigningConfiguration(signing).build().execute();
            } else if(args[0].equals("test")) {
                var signer=new ApkSigner.SignerConfig.Builder("mythic-upload",config.getPrivateKey(),config.getCertificates()).build();
                new ApkSigner.Builder(List.of(signer)).setInputApk(Path.of(args[2]).toFile()).setOutputApk(Path.of(args[3]).toFile()).build().sign();
            } else throw new IllegalArgumentException();
            System.out.println("Signed artifact generated with verified original Mythic certificate; credentials stayed in memory.");
        } catch(Exception error) {
            System.err.println("Artifact operation failed: "+error.getClass().getSimpleName()+"; credential details suppressed.");System.exit(1);
        }
    }
}
