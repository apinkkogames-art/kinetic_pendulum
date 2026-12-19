# Vendor consumer rules cover Room, MediaPipe JNI, CameraX, GMA, UMP and Lottie.
# Add only a demonstrated application reflection/JNI edge here. Never keep all classes.
-keepattributes SourceFile,LineNumberTable

# FIX-R3: reproduced optimized model initialization failure in MessageSchema:
# SystemInfo.hostEnvironment_ was removed although its schema reads it by name.
# Protobuf Lite's upstream rule preserves reflected fields, not entire SDKs.
# https://github.com/protocolbuffers/protobuf/blob/main/java/lite/proguard.pgcfg
-keepclassmembers class * extends com.google.protobuf.GeneratedMessageLite {
    <fields>;
}

# Observed on POCO in optimized Graph.<clinit>: Flogger's caller finder requires
# this real factory frame. Keep just this factory, not the Flogger package.
-keep class com.google.common.flogger.FluentLogger {
    public static com.google.common.flogger.FluentLogger forEnclosingClass();
}
# The installed Flogger 0.6 backend creates a Throwable and skips a fixed frame.
# Inlining this backend into the factory also removes the frame it expects.
-keep class com.google.common.flogger.backend.system.StackBasedCallerFinder {
    public java.lang.String findLoggingClass(java.lang.Class);
    public com.google.common.flogger.LogSite findLogSite(java.lang.Class, int);
}
# PacketCreator.nativeCreateProto reads these exact fields through JNI GetFieldID.
# Observed native abort after Graph initialization: NoSuchFieldError typeName.
-keepclassmembers class com.google.mediapipe.framework.ProtoUtil$SerializedMessage {
    java.lang.String typeName;
    byte[] value;
}
# Graph::CallbackToJava looks up process(List) on the concrete callback object;
# CreateJavaPacket then looks up Packet.create(long). Neither edge is visible to R8.
-keep interface com.google.mediapipe.framework.PacketListCallback {
    public void process(java.util.List);
}
-keepclassmembers class * implements com.google.mediapipe.framework.PacketListCallback {
    public void process(java.util.List);
}
-keep class com.google.mediapipe.framework.Packet {
    public static com.google.mediapipe.framework.Packet create(long);
}
