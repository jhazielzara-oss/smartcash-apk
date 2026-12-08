[app]

title = SmartCash
package.name = smartcash
package.domain = org.smartcash

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 0.1

requirements = python3,kivy,requests,pillow,qrcode,urllib3,chardet,idna,certifi

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.build_tools_version = 33.0.2

[buildozer]

log_level = 2
warn_on_root = 1
