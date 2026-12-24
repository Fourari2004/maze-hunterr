[app]

title = Maze Hunter
package.name = mazehunter
package.domain = org.mazehunter
source.dir = .
source.include_exts = py,png,jpg,jpeg,txt
source.exclude_dirs = .git,build,dist,__pycache__,.venv,venv
version = 1.0.0
requirements = python3,pygame,numpy
orientation = landscape
fullscreen = 1
icon.filename = assets/logos/logo.png

android.api = 36
android.minapi = 24
android.ndk = 29
android.archs = arm64-v8a
android.skip_update = True
android.accept_sdk_license = True

p4a.branch = develop
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 0
