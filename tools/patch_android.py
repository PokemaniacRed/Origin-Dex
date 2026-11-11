"""Run on the build server after `npx cap add android`: sets the version from the build number and signs
release builds with release.keystore, so every new APK installs over the previous one (keeping your progress)."""
import os, re, sys
p = 'android/app/build.gradle'; s = open(p).read()
n = int(os.environ.get('BUILD_NUMBER', '1'))
s = re.sub(r'versionCode \d+', f'versionCode {n}', s)
s = re.sub(r'versionName "[^"]*"', f'versionName "1.0.{n}"', s)
if 'signingConfigs' not in s:
    s = s.replace('    buildTypes {', '''    signingConfigs {
        release {
            storeFile file("../../release.keystore")
            storePassword "origindex-keystore"
            keyAlias "origindex"
            keyPassword "origindex-keystore"
        }
    }
    buildTypes {''', 1)
    s = re.sub(r'(release \{\n)(\s+)(minifyEnabled)', r'\1\2signingConfig signingConfigs.release\n\2\3', s, count=1)
open(p, 'w').write(s)
if 'signingConfig signingConfigs.release' not in s: sys.exit('could not add signing config')
print('patched', p, 'version', n)
