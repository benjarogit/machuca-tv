# Build 1065 · static findings

16 December 2026 · European Mi TV 4S · machuca

## What we compared

The [European firmware discussion](https://4pda.to/forum/index.php?showtopic=992632&st=3240) lists the stock update for RTT2.211214.001.1065. Reference archive SHA-256 is `40209ebec6be98c438234f86d69b6a1f289a9c1bb7fb8f8b5c8e661ea42a7a92`. Its metadata identifies machuca, SDK 30 and the 5 December 2023 patch level. This digest identifies a shared release. Package trust on any particular device remains unverified.

### Kernel and board

The stock kernel identifies itself as 4.9.243+-ab1065. The [MiCode Makefile](https://github.com/MiCode/MiTV_OpenSource/blob/699ab8663cd19cb010a167de3798ae7ed7d69081/apollo/linux_core/mstar_repo/misdk/linuxkernel/4.9/Makefile) specifies 4.9.118. An [M7322 overlay](https://github.com/MiCode/MiTV_OpenSource/blob/699ab8663cd19cb010a167de3798ae7ed7d69081/apollo/linux_core/mstar_repo/misdk/linuxkernel/4.9/arch/arm64/boot/dts/m7322_Xiaomi_machuca_overlay.dts) exists. The [link script](https://github.com/MiCode/MiTV_OpenSource/blob/699ab8663cd19cb010a167de3798ae7ed7d69081/apollo/linux_core/mstar_repo/misdk/linuxkernel/4.9/genlink.sh#L53-L58) expects mstar2 and mstar3party at paths we could not locate in that kernel directory. No build was attempted.

The OTA contains multiple 55-inch CSOT panel profiles. Its display modules report Linux 4.9.243+ and ARM64 module versioning. The presence of a profile alone cannot identify the panel in a specific unit.

### Android framework

The vendor manifest targets [FCM level 3](https://source.android.com/docs/core/architecture/vintf/fcm). [Android 13 r1](https://android.googlesource.com/platform/hardware/interfaces/+/refs/tags/android-13.0.0_r1/compatibility_matrices/compatibility_matrix.3.xml) includes this matrix. The [Android 14 r1 directory](https://android.googlesource.com/platform/hardware/interfaces/+/refs/tags/android-14.0.0_r1/compatibility_matrices/) omits it. This is why the first comparison uses Android 13. A complete VINTF check remains open.

The stock configuration matched 185 general and 4 ARM64 settings in the [P 4.9 baseline](https://android.googlesource.com/kernel/configs/+/refs/tags/android-13.0.0_r1/p/android-4.9/) used for this level. The checker treats an absent option as disabled. Each conditional group passes if its conditions do not apply or if all its requirements hold.

### TV hardware

Static analysis with REA 6.4.0 and Ghidra 12.1.4 found that the HDMI-CEC port query reaches a MediaTek driver interface. The input-count query uses a separate RPC service. A replacement system must account for both paths.

For HDMI-CEC, TV Input, Hardware Composer and Gralloc we counted 30 distinct direct library names. Fourteen were present in the vendor image and sixteen appeared in the [ARM VNDK 30 and LLNDK lists](https://android.googlesource.com/platform/prebuilts/vndk/v30/+/refs/tags/android-13.0.0_r1/arm/configs/). We matched 506 strong imports by name, counting a name once per module. The comparison used vendor exports, VNDK 30, ARM API 30 NDK stubs and the [EGL](https://android.googlesource.com/platform/frameworks/native/+/refs/tags/android-13.0.0_r1/opengl/libs/libEGL.map.txt) and [libsync](https://android.googlesource.com/platform/system/core/+/refs/tags/android-13.0.0_r1/libsync/libsync.map.txt) export maps. This does not verify symbol versions, calling conventions, linker namespaces, transitive dependencies or runtime behaviour. The included script checks only the kernel settings.

## What would change the assessment?

A matching source tree, a full compatibility report for a named system build, or documented display and HDMI support on this board would each help. A verified restoration path and a long-term maintenance plan for the kernel and vendor services are still missing. No installation or hardware test is proposed.
