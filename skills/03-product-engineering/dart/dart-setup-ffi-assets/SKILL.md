# Dart Native Assets: C/C++ Compilation and Packaging Guide

## Core Approach

The system uses two hook scripts in the `hook/` directory:
- **`hook/build.dart`**: Compiles C sources or downloads prebuilt binaries
- **`hook/link.dart`**: Applies tree-shaking optimizations to remove unused symbols

## Two Integration Methods

**Method 1: Local Compilation with Tree-Shaking (Recommended)**
- Requires pre-installed platform compilers (Xcode, GCC, MSVC)
- Achieves maximum size optimization by stripping unused symbols
- Works completely offline
- Uses `package:native_toolchain_c` for programmatic toolchain execution

**Method 2: Precompiled Downloads**
- Eliminates host toolchain requirements
- Faster execution but requires network access
- Includes cryptographic verification (MD5/SHA-256) against hash lookup tables
- Supports offline fallback via configuration flags

## Key Requirements

According to the guide: "Keep all file resolving platform-independent. Never hardcode absolute target paths, shell scripts, or system command variables."

For tree-shaking implementations, you must "map the target Dart method names back to their raw native C symbol names using a record use mapping" stored as `.g.dart` files under `lib/src/third_party/`.

Downloaded precompiled binaries require integrity checks—"Downloaded prebuilt binaries must be checked against preconfigured lookup tables containing MD5 or SHA-256 hashes."

## Verification Steps

Complete the process by running `dart test`, confirming binary outputs exist in platform-specific locations, validating that only required symbols export (using `nm` or `dumpbin`), and testing offline compliance with network disabled.
