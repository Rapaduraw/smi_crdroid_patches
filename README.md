# SMI crDroid Classic patches

Motorola RAZR i (XT890 / smi), Android 4.4.4, RC1 TLS-D5.

This repository contains the complete local patch series relative to the pinned
crDroid Classic / LineageOS / HazouPH / AOSP source revisions in `default.xml`.
Patches are grouped by Android project path, in application order. Original
commit authors and messages are retained for linear history. The final media
fixes and OpenSSL integration are consolidated to reproduce the release trees;
see `HISTORY/` for original commit attribution and `BASE_REVISIONS.tsv` for
base commits, original target commits, and target tree IDs.

## Build from a clean source directory

After publishing this repository, substitute its actual URL below. Use a Repo
client compatible with the legacy manifest and the usual KitKat build host
(Ubuntu 16.04, JDK 7, Python 2 for Android build tools, Python 3 for patch tools).
Configure Git user.name and user.email before applying patches.

```sh
mkdir -p ~/android/crdroid44-clean
cd ~/android/crdroid44-clean
repo init -u <PATCH_REPOSITORY_URL> -b master
repo sync -j4
# Keep this separate from the source tree; do not add the old local manifest.
git clone -b master <PATCH_REPOSITORY_URL> ~/android/smi-patches-clean
bash ~/android/smi-patches-clean/apply_patch.sh "$PWD"
source build/envsetup.sh
lunch crdroid_smi-userdebug
export USE_CCACHE=1
make -j12 crdroid
```

The manifest already includes the device dependencies and excludes the duplicate
external/tinyalsa project. It pins upstream bases, not unpublished local commits.
Do not run HazouPH's apply_patch.sh on top of this series: the required changes
are already included. Do not repo sync again over a patched checkout without
preserving local work. The historical local manifest is provided for reference
only, not as an additional overlay. A sync may require fetching full history
if an upstream branch no longer contains a pinned revision.

## Status and limits

The export verifies exact target Git trees by applying the patches to an isolated
index. A clean Repo sync and complete build with the published patch repository
must still be verified. Ignored/generated files and untracked files are not
included. The Conscrypt x86 prebuilts are represented by Git binary patches;
review their provenance, notices and redistribution requirements before upload.
The ROM is a legacy experimental release, not a current security platform.
TLS 1.3 is opt-in and applies to compatible default Java SSL socket users.

## Credits

- crDroid Classic: https://github.com/crdroid-classic/android/tree/4.4
- HazouPH: https://github.com/HazouPH (device, kernel and compatibility patches)
- https://github.com/HazouPH/smi_patches
- hsw: https://github.com/hsw/android-kitkat-tls12
- AOSP, CyanogenMod / LineageOS, Intel, Conscrypt, BoringSSL and OpenSSL contributors.

Individual patch authors retain their original attribution. Upstream licenses
and notices apply to the corresponding components; no blanket license change
is intended. The matching kernel source is pinned in the manifest.
