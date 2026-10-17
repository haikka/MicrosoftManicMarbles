# Original runtime observation feasibility

## Current result

No full Windows gameplay trace has been obtained. Static and isolated x86 execution remain useful and continue independently.

The host reports x86_64. No Wine/QEMU was initially on PATH. A local Wine package was then fetched from the [official macOS package repository](https://github.com/Gcenx/macOS_Wine_builds), whose documentation describes32/64-bit Windows support and bundled dependencies. Nothing was installed in Applications or system paths.

Package: wine-stable-11.0_1-osx64.tar.xz,185,303,032 bytes, publisher asset SHA256 b50dc50ec7f41d58b115a6b685d4d1315ba3c797bd3aa0f49213f2703cb82388. Download hash matches. During the experiment, running its CLI with --version returned wine-11.0. The2026-10-16 workspace cleanup removed the unused expanded app and retained the verified installer at `work/wine-runtime/wine-stable.tar.xz`, with logs and metadata. Restore the bundle from that archive before repeating the runtime experiment; the historical failure below is unchanged.

## Blocking experiment

Wine prefix initialization was attempted with an explicit project-local prefix and disabled optional Mono/HTML components. The Wine server reports:

> Can't check in server_mach_port

The setup command reports exit0 despite that fatal server message; no registry or functioning prefix is created. A separate short-prefix probe under /private/tmp produces the same error, so the long project prefix is not the explanation. Temporary probe files were removed normally.

The [Wine11 server source](https://github.com/wine-mirror/wine/blob/wine-11.0/server/mach.c) emits this exact message when bootstrap_register2 for its server Mach port fails. The message does not report the kernel return code. A managed-process bootstrap/sandbox limitation is a strong inference, not a proven kernel diagnosis. The available permission API does not expose Mach-service registration, and no security protection was disabled or bypassed.

Logs/metadata remain under work/wine-runtime/ and work/wine-release*.json. The original game was **not launched**, so this result says nothing about its DirectDraw compatibility, missing game files or original frame rate.

## Next evidence that would help

A functioning normal-terminal Wine prefix or a configured Windows95/98 environment outside the current execution limitation would permit startup/file-access and per-update logging. Any successful run should use a separate writable copy of App, preserving original files. Record environment/display settings, binary hash and input sequence; compare update rate across at least two performance/display configurations. Do not assume Wine timing itself recreates period hardware.

No Windows OS image is included in the supplied archive. Creating a faithful full-system environment therefore also requires a legitimate external OS installation/runtime configuration. This does not prevent further recovery of code, assets, controls, audio and rendering from the supplied files. The persistent goal must not be declared blocked solely because this runtime experiment failed.
