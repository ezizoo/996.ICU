import os
import sys
from setuptools import setup, find_packages

PROJ_NAME = "gen-license"
AUTHOR = "Zombie110year"
EMAIL = "zombie110year@outlook.com"

# * 项目主页
URL = "https://github.com/zombie110year/gen-license"

# * 版本号
VERSION = "0.0.2"

# * 短描述
DESCRIPTION = "Generate LICENSE Files"

# * 长描述
try:
    with open("README.md", "rt", encoding="utf-8") as file:
        LONG_DESCRIPTION = file.read()
except IOError as e:
    print("warning: could not read README.md: {}".format(e), file=sys.stderr)
    LONG_DESCRIPTION = DESCRIPTION

# * 协议
try:
    with open("LICENSE", "rt", encoding="utf-8") as file:
        LICENSE = file.read()
except IOError as e:
    print("warning: could not read LICENSE: {}".format(e), file=sys.stderr)
    LICENSE = ""

# * 包的分类
CLASSIFIERS = []

# * 搜索包的关键字
KEYWORDS = []

# * 包所支持的平台
PLATFORMS = [
    "win32",
    "linux",
]

# * entry_points 包的程序入口.

ENTRY = {
    'console_scripts': [
        "gen-license = genlicense:main"
    ],
}

# * 该程序的依赖项

REQUIRE = []

setup(
    name=PROJ_NAME,
    version=VERSION,
    author=AUTHOR,
    author_email=EMAIL,
    license=LICENSE,
    description=DESCRIPTION,
    long_description=LONG_DESCRIPTION,
    url=URL,
    packages=['genlicense'],
    classifiers=CLASSIFIERS,
    keywords=KEYWORDS,
    platforms=PLATFORMS,
    entry_points=ENTRY,
    include_package_data=True,          # 添加包内资源文件
)
