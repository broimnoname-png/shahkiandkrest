[app]

title = Шахматы и Шашки
package.name = chesscheckers
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf

version = 1.0
requirements = python3,kivy
p4a.branch = develop
orientation = portrait
fullscreen = 0

[buildozer]

log_level = 2
warn_on_root = 1

[app:source.include_patterns]

[app:source.exclude_patterns]

[app:source.exclude_dirs]

[app:source.general_exclusions]

[android]

arch = armeabi-v7a
permissions = INTERNET,VIBRATE

[android:dependencies]

[android:android_apis]

[android:service]

[ios]

# iOS не собирается и не требуется
