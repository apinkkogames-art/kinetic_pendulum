# Read Windows default render endpoint and emulator session levels. No setter is called.
$ErrorActionPreference='Stop'
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Collections.Generic;
using System.Diagnostics;
[ComImport,Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMEnumerator {}
[ComImport,Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMMEnumerator {
 void EnumAudioEndpoints(int flow,int state,out object devices);
 void GetDefaultAudioEndpoint(int flow,int role,out IMMDevice device);
}
[ComImport,Guid("D666063F-1587-4E43-81F1-B948E807363F"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMMDevice {
 void Activate(ref Guid iid,uint context,IntPtr param,[MarshalAs(UnmanagedType.IUnknown)] out object obj);
 void OpenPropertyStore(int access,out object store);
 void GetId([MarshalAs(UnmanagedType.LPWStr)] out string id);
 void GetState(out int state);
}
[ComImport,Guid("5CDF2C82-841E-4546-9722-0CF74078229A"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IEndpointVolume {
 void Register(IntPtr p);void Unregister(IntPtr p);void GetChannelCount(out uint n);
 void SetMasterVolumeLevel(float v,Guid g);void SetMasterVolumeLevelScalar(float v,Guid g);
 void GetMasterVolumeLevel(out float v);void GetMasterVolumeLevelScalar(out float v);
 void SetChannelVolumeLevel(uint n,float v,Guid g);void SetChannelVolumeLevelScalar(uint n,float v,Guid g);
 void GetChannelVolumeLevel(uint n,out float v);void GetChannelVolumeLevelScalar(uint n,out float v);
 void SetMute([MarshalAs(UnmanagedType.Bool)] bool m,Guid g);void GetMute([MarshalAs(UnmanagedType.Bool)] out bool m);
}
[ComImport,Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISessionManager {
 void GetAudioSessionControl(IntPtr guid,uint flags,out object control);
 void GetSimpleAudioVolume(IntPtr guid,uint flags,out object volume);
 void GetSessionEnumerator(out ISessionEnumerator enumerator);
}
[ComImport,Guid("E2F5BB11-0570-40CA-ACDD-3AA01277DEE8"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISessionEnumerator {
 void GetCount(out int n);void GetSession(int index,out ISessionControl control);
}
[ComImport,Guid("BFB7FF88-7239-4FC9-8FA2-07C950BE9C6D"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISessionControl {
 void GetState(out int state);void GetDisplayName([MarshalAs(UnmanagedType.LPWStr)] out string name);
 void SetDisplayName(string s,Guid g);void GetIconPath(out IntPtr path);void SetIconPath(string p,Guid g);
 void GetGroupingParam(out Guid g);void SetGroupingParam(Guid g,Guid context);
 void RegisterAudioSessionNotification(IntPtr p);void UnregisterAudioSessionNotification(IntPtr p);
 void GetSessionIdentifier(out IntPtr s);void GetSessionInstanceIdentifier(out IntPtr s);
 void GetProcessId(out uint pid);
}
[ComImport,Guid("87CE5498-68D6-44E5-9215-6DA47EF883D8"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISimpleVolume {
 void SetMasterVolume(float v,Guid g);void GetMasterVolume(out float v);
 void SetMute([MarshalAs(UnmanagedType.Bool)] bool v,Guid g);void GetMute([MarshalAs(UnmanagedType.Bool)] out bool v);
}
public class HostAudioReader {
 public static string Read() {
  var lines=new List<string>();var en=(IMMEnumerator)new MMEnumerator();IMMDevice d;
  en.GetDefaultAudioEndpoint(0,1,out d);string id;d.GetId(out id);lines.Add("Default multimedia render endpoint: "+id);
  object obj;Guid iid=typeof(IEndpointVolume).GUID;d.Activate(ref iid,23,IntPtr.Zero,out obj);
  var volume=(IEndpointVolume)obj;float v;bool muted;volume.GetMasterVolumeLevelScalar(out v);volume.GetMute(out muted);
  lines.Add("Endpoint scalar="+v+" mute="+muted);
  iid=typeof(ISessionManager).GUID;d.Activate(ref iid,23,IntPtr.Zero,out obj);
  ISessionEnumerator sessions;((ISessionManager)obj).GetSessionEnumerator(out sessions);int count;sessions.GetCount(out count);
  for(int i=0;i<count;i++) {
   ISessionControl s;sessions.GetSession(i,out s);uint pid;s.GetProcessId(out pid);
   try { var p=Process.GetProcessById((int)pid);
    if(p.ProcessName.IndexOf("qemu",StringComparison.OrdinalIgnoreCase)<0 && p.ProcessName.IndexOf("emulator",StringComparison.OrdinalIgnoreCase)<0) continue;
    var sv=(ISimpleVolume)s;sv.GetMasterVolume(out v);sv.GetMute(out muted);int state;s.GetState(out state);
    lines.Add("Emulator session process="+p.ProcessName+" pid="+pid+" scalar="+v+" mute="+muted+" state="+state);
   } catch(ArgumentException) {}
  }
  return String.Join(Environment.NewLine,lines);
 }
}
'@
[HostAudioReader]::Read()
Get-CimInstance Win32_SoundDevice | Select-Object Name,Status | Format-Table -AutoSize | Out-String
