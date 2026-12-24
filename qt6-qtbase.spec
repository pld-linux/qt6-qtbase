# Note on packaging .cmake files for plugins:
# Base Qt6${component}Config.cmake file includes all existing Qt6${component}_*Plugin.cmake
# files, which trigger check for presence of plugin module in filesystem.
# Thus, for plugins separated into subpackages, we package plugins .cmake file
# together with module, and the rest of .cmake files in appropriate -devel subpackage.
#
# TODO:
# - lipi bcond/BRs?
# - -doc/-doc-qch mess: make packages per library (then split qt6-doc and qt6-doc-qch) or per submodule (like in qt5)?
# - move files out of Qt6Qml/Qt6Qml-devel to packages they belong to
# - build qtopenapi component (BR: maven)
#
# Conditional build:
# -- build targets
%bcond_without	doc				# Documentation
# -- features
%bcond_without	cups				# CUPS printing support
%bcond_with	directfb			# DirectFB platform support
%bcond_without	egl				# EGL (EGLFS, minimal EGL) platform support
%bcond_with	fbx				# Autodesk FBX SDK support (proprietary)
%bcond_without	gtk				# GTK+ theme integration
%bcond_without	kerberos5			# KRB5 GSSAPI Support
%bcond_without	kms				# KMS platform support
%bcond_without	libinput			# libinput support
%bcond_with	opengl_desktop			# Use "desktop" OpenGL API
%bcond_without	openxr				# XR devices support
%bcond_with	gles				# Use OpenGL ES API
%bcond_without	pch				# pch (pre-compiled headers) in qmake
%bcond_without	statx				# build without statx()
%bcond_with	systemd				# logging to journald
%bcond_without	tslib				# tslib support
# -- databases
%bcond_without	mysql				# MySQL plugin
%bcond_without	odbc				# unixODBC plugin
%bcond_without	pgsql				# PostgreSQL plugin
%bcond_without	sqlite3				# SQLite3 plugin
%bcond_without	ibase				# ibase (InterBase/Firebird) plugin
%bcond_with	ibmdb2				# IBM DB2 support
%bcond_with	oci				# OCI (Oracle) support
# -- SIMD CPU instructions
%bcond_with	sse2				# use SSE2 instructions
%bcond_with	sse3				# use SSE3 instructions (since: Intel middle Pentium4, AMD Athlon64)
%bcond_with	ssse3				# use SSSE3 instructions (Intel since Core2, Via Nano)
%bcond_with	sse41				# use SSE4.1 instructions (Intel since middle Core2)
%bcond_with	sse42				# use SSE4.2 instructions (the same)
%bcond_with	avx				# use AVX instructions (Intel since Sandy Bridge, AMD since Bulldozer)
%bcond_with	avx2				# use AVX2 instructions (Intel since Haswell)
# -- build system
%bcond_with	samurai				# use ninja instead of samurai

%ifnarch %{ix86} %{x8664} x32 sparc sparcv9 alpha ppc
%undefine	with_ibase
%endif
%ifarch	athlon
%define		with_3dnow	1
%endif
%ifarch athlon pentium3 pentium4 %{x8664} x32
%define		with_mmx	1
%endif
%ifarch pentium4 %{x8664} x32
%define		with_sse2	1
%endif
# QTBUG-36129
%ifnarch %{arm} aarch64
%define		with_red_reloc	1
%endif
%ifnarch %{x8664} aarch64
%undefine	with_qtwebengine
%endif
%ifarch %{x86_with_sse} %{arm_with_neon}
%define		with_simd	1
%endif
%define		specflags	%{!?with_simd:-DDISABLE_SIMD -DPFFFT_SIMD_DISABLE}

# cmake autogen (moc/uic/rcc) spawns many threads per job; on high-core
# machines this exhausts RLIMIT_NPROC and aborts the build. Cap to 16.
%define		_smp_ncpus_max	16

%define		icu_abi		78
%define		next_icu_abi	%(echo $((%{icu_abi} + 1)))

%if %{without opengl_desktop} && %{without gles}
%ifarch %{arm} aarch64
%define		with_gles		1
%else
%define		with_opengl_desktop	1
%endif
%endif

%ifarch %{x8664} aarch64 armv7hl armv7hnl pentium4
%define		with_qml_jit	1
%endif

Summary:	Qt6 Library
Summary(pl.UTF-8):	Biblioteka Qt6
Name:		qt6-qtbase
Version:	6.12.1
Release:	1
License:	LGPL v3 or GPL v2 or GPL v3 or commercial
Group:		X11/Libraries
Source0:	https://download.qt.io/official_releases/qt/6.12/%{version}/submodules/qtbase-everywhere-src-%{version}.tar.xz
# Source0-md5:	c6543c882c2bf040302030c289744dd9
Patch0:		system-cacerts.patch
Patch3:		no-implicit-sse2.patch
Patch4:		x32.patch
URL:		https://www.qt.io/
%{?with_directfb:BuildRequires:	DirectFB-devel}
BuildRequires:	EGL-devel
%{?with_ibase:BuildRequires:	Firebird-devel}
BuildRequires:	GConf2-devel
%if %{with kms}
BuildRequires:	Mesa-libgbm-devel
%endif
BuildRequires:	OpenGL-devel
%if %{with kms} || %{with gles}
BuildRequires:	OpenGLESv2-devel
%endif
%{?with_gles:BuildRequires:	OpenGLESv3-devel}
%{?with_openxr:BuildRequires:	OpenXR-devel >= 1.0.29}
%{?with_qtwebengine:BuildRequires:	Qt6WebEngine-devel}
BuildRequires:	Vulkan-Loader-devel
BuildRequires:	alsa-lib-devel
BuildRequires:	at-spi2-core-devel
BuildRequires:	bluez-libs-devel
# qdoc
BuildRequires:	clang-devel
BuildRequires:	cmake >= 3.22
%{?with_cups:BuildRequires:	cups-devel >= 1.4}
BuildRequires:	dbus-devel >= 1.2
BuildRequires:	double-conversion-devel
%{?with_fbx:BuildRequires:	fbxsdk-devel}
BuildRequires:	ffmpeg-devel
BuildRequires:	flite-devel
BuildRequires:	fontconfig-devel
BuildRequires:	freetype-devel >= 2.2.0
%{?with_pch:BuildRequires:	gcc >= 5:4.0}
BuildRequires:	gdb
BuildRequires:	glib2-devel >= 1:2.32.0
BuildRequires:	grpc-devel
BuildRequires:	gstreamer-devel >= 1.0
BuildRequires:	gstreamer-gl-devel >= 1.0
BuildRequires:	gstreamer-plugins-bad-devel >= 1.0
BuildRequires:	gstreamer-plugins-base-devel >= 1.0
%{?with_gtk:BuildRequires:	gtk+3-devel >= 3.6}
BuildRequires:	gypsy-devel
BuildRequires:	harfbuzz-devel >= 4.3.0
BuildRequires:	harfbuzz-subset-devel >= 4.3.0
%{?with_kerberos5:BuildRequires:	heimdal-devel}
BuildRequires:	hunspell-devel
%{?with_ibmdb2:BuildRequires:	ibm-db2-clidriver-devel}
BuildRequires:	jasper-devel
BuildRequires:	lcms2-devel
BuildRequires:	libb2-devel
%if %{with kms}
BuildRequires:	libdrm-devel
%endif
# see dependency on libicu version below
BuildRequires:	libicu-devel < %{next_icu_abi}
BuildRequires:	libicu-devel >= %{icu_abi}
%{?with_libinput:BuildRequires:	libinput-devel}
BuildRequires:	libjpeg-devel
BuildRequires:	libmng-devel
BuildRequires:	libpng-devel >= 2:1.6.0
BuildRequires:	libstdc++-devel >= 6:10
BuildRequires:	liburing-devel
BuildRequires:	libva-devel
BuildRequires:	libwebp-devel
BuildRequires:	libxcb-devel >= 1.12
BuildRequires:	libxml2-devel
BuildRequires:	minizip-devel
BuildRequires:	mtdev-devel
%{?with_mysql:BuildRequires:	mysql-devel}
%{!?with_samurai:BuildRequires:	ninja >= 1.7.2}
BuildRequires:	openssl-devel >= 1.1.1
BuildRequires:	opus-devel >= 1.3.1
%{?with_oci:BuildRequires:	oracle-instantclient-devel}
BuildRequires:	pciutils-devel
BuildRequires:	pcre2-16-devel >= 10.20
BuildRequires:	pcsc-lite-devel
BuildRequires:	pipewire-devel >= 0.3
BuildRequires:	pkgconfig
BuildRequires:	poppler-cpp-devel
%{?with_pgsql:BuildRequires:	postgresql-devel}
BuildRequires:	protobuf-c-devel
BuildRequires:	protobuf-devel
BuildRequires:	pulseaudio-devel
BuildRequires:	python3 >= 1:3.8
BuildRequires:	python3-devel-tools
BuildRequires:	python3-html5lib
BuildRequires:	python3-modules >= 1:3.8
BuildRequires:	re2-devel >=  20230601
BuildRequires:	rpm-build >= 4.6
BuildRequires:	rpmbuild(macros) >= 2.047
%{?with_samurai:BuildRequires:	samurai}
BuildRequires:	sed >= 4.0
BuildRequires:	snappy-devel
BuildRequires:	speech-dispatcher-devel
%{?with_sqlite3:BuildRequires:	sqlite3-devel}
%{?with_systemd:BuildRequires:	systemd-devel}
BuildRequires:	tar >= 1:1.22
%{?with_tslib:BuildRequires:	tslib-devel}
BuildRequires:	udev-devel
%{?with_odbc:BuildRequires:	unixODBC-devel >= 2.3.0}
BuildRequires:	wayland-devel >= 1.15
BuildRequires:	xcb-util-cursor-devel >= 0.1.1
BuildRequires:	xcb-util-devel >= 0.1.1
BuildRequires:	xcb-util-image-devel >= 0.3.9
BuildRequires:	xcb-util-keysyms-devel >= 0.3.9
BuildRequires:	xcb-util-renderutil-devel >= 0.3.9
BuildRequires:	xcb-util-wm-devel >= 0.3.9
BuildRequires:	xorg-lib-libICE-devel
BuildRequires:	xorg-lib-libSM-devel
BuildRequires:	xorg-lib-libX11-devel
BuildRequires:	xorg-lib-libXcursor-devel
BuildRequires:	xorg-lib-libXext-devel
BuildRequires:	xorg-lib-libXfixes-devel
BuildRequires:	xorg-lib-libXi-devel
BuildRequires:	xorg-lib-libXinerama-devel
BuildRequires:	xorg-lib-libXrandr-devel
BuildRequires:	xorg-lib-libXrender-devel >= 0.6
BuildRequires:	xorg-lib-libxkbcommon-devel >= 0.9.0
BuildRequires:	xorg-lib-libxkbcommon-x11-devel >= 0.9.0
BuildRequires:	xz
BuildRequires:	zlib-devel >= 1.0.8
BuildRequires:	zstd-devel >= 1.3
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%define		_enable_debug_packages	0

%define		filterout	-flto

%define		qt6dir		%{_libdir}/qt6

%description
Qt is a software toolkit for developing applications.

%description -l pl.UTF-8
Qt to programowy toolkit do tworzenia aplikacji.

%package -n Qt6Concurrent
Summary:	Qt6 Concurrent library
Summary(pl.UTF-8):	Biblioteka Qt6 Concurrent
Group:		Libraries
Requires:	Qt6Core = %{version}

%description -n Qt6Concurrent
The Qt6 Concurrent library provides high-level APIs that make it
possible to write multi-threaded programs without using low-level
threading primitives.

%description -n Qt6Concurrent -l pl.UTF-8
Biblioteka Qt6 Concurrent udostępnia wysokopoziomowe API umożliwiające
pisanie wielowątkowych programów bez wykorzystywania niskopoziomowych
elementów związanych z wątkami.

%package -n Qt6Concurrent-devel
Summary:	Qt6 Concurrent library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Concurrent - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Concurrent = %{version}
Requires:	Qt6Core-devel = %{version}

%description -n Qt6Concurrent-devel
Header files for Qt6 Concurrent library.

%description -n Qt6Concurrent-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Concurrent.

%package -n Qt6Core
Summary:	Qt6 Core library
Summary(pl.UTF-8):	Biblioteka Qt6 Core
Group:		Libraries
Requires:	pcre2-16 >= 10.20
Requires:	zlib >= 1.0.8
Requires:	zstd >= 1.3
Obsoletes:	Qt6JsonRpc < 6.8.1
Obsoletes:	Qt6LanguageServer < 6.8.1

%description -n Qt6Core
Qt6 Core library provides core non-GUI functionality.

%description -n Qt6Core -l pl.UTF-8
Biblioteka Qt6 Core zawiera podstawową funkcjonalność nie związaną z
graficznym interfejsem użytkownika (GUI).

%package -n Qt6Core-devel
Summary:	Qt6 Core library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Core - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Core = %{version}
%requires_ge	libicu-devel
Requires:	libstdc++-devel >= 6:4.7
Requires:	pcre2-16-devel >= 10.20
Requires:	qt6-build = %{version}
# for qtpaths, but it pulls also Qt6{Gui,Network,OpenGL,Widgets} (FIXME)
Requires:	qt6-qttools = %{version}
Requires:	zlib-devel >= 1.0.8

%description -n Qt6Core-devel
Header files for Qt6 Core library.

%description -n Qt6Core-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Core.

%package -n Qt6DBus
Summary:	Qt6 DBus library
Summary(pl.UTF-8):	Biblioteka Qt6 DBus
Group:		Libraries
Requires:	Qt6Core = %{version}
Requires:	dbus-libs >= 1.2

%description -n Qt6DBus
The Qt6 D-Bus library is a Unix-only library that you can use to
perform Inter-Process Communication using the D-Bus protocol.

%description -n Qt6DBus -l pl.UTF-8
Biblioteka Qt6 D-Bus to wyłącznie uniksowa biblioteka pozwalająca na
komunikację międzyprocesową (IPC) przy użyciu protokołu D-Bus.

%package -n Qt6DBus-devel
Summary:	Qt6 DBus library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 DBus - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6DBus = %{version}
Requires:	dbus-devel >= 1.2

%description -n Qt6DBus-devel
Header files for Qt6 DBus library.

%description -n Qt6DBus-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 DBus.

%package -n Qt6DeviceDiscoverySupport-devel
Summary:	Qt6 DeviceDiscoverySupport library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 DeviceDiscoverySupport - pliki programistyczne
Group:		Development/Libraries
# for (subset of) Qt6Core headers
Requires:	Qt6Core-devel = %{version}

%description -n Qt6DeviceDiscoverySupport-devel
Qt6 DeviceDiscoverySupport library - development files.

%description -n Qt6DeviceDiscoverySupport-devel -l pl.UTF-8
Biblioteka Qt6 DeviceDiscoverySupport - pliki programistyczne.

%package -n Qt6FbSupport-devel
Summary:	Qt6 FbSupport library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 FbSupport - pliki programistyczne
Group:		Development/Libraries
# for (subset of) Qt6Core headers
Requires:	Qt6Core-devel = %{version}

%description -n Qt6FbSupport-devel
Qt6 FbSupport library - development files.

%description -n Qt6FbSupport-devel -l pl.UTF-8
Biblioteka Qt6 FbSupport - pliki programistyczne.

%package -n Qt6Gui
Summary:	Qt6 Gui library
Summary(pl.UTF-8):	Biblioteka Qt6 Gui
Group:		Libraries
Requires:	Qt6Core = %{version}
# for ibus platforminputcontext plugin
Requires:	Qt6DBus = %{version}
# for compose platforminputcontext plugin
Requires:	xorg-lib-libxkbcommon >= 0.9.0
Suggests:	Qt6Gui-platform-xcb
Suggests:	Qt6WaylandClient

%description -n Qt6Gui
The Qt6 GUI library provides the basic enablers for graphical
applications written with Qt 6.

%description -n Qt6Gui -l pl
Biblioteka Qt6 Gui udostępnia podstawową funkcjonalność dla
graficznych aplikacji napisanych z użyciem Qt 6.

%package -n Qt6Gui-generic-libinput
Summary:	Qt6 Gui generic input plugin for libinput
Summary(pl.UTF-8):	Ogólna wtyczka wejścia Qt6 Gui z libinput
Group:		Libraries
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-generic-libinput
Qt6 Gui generic input plugin to get mouse, keyboard and touch events
via libinput.

%description -n Qt6Gui-generic-libinput -l pl.UTF-8
Ogólna wtyczka wejścia Qt6 Gui do pobierania zdarzeń myszy, klawiatury
i dotykowych poprzez libinput.

%package -n Qt6Gui-generic-tslib
Summary:	Qt6 Gui generic input plugin for TSlib (touchscreen panel events)
Summary(pl.UTF-8):	Ogólna wtyczka wejścia Qt6 Gui z TSlib (zdarzeń z paneli dotykowych)
Group:		Libraries
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-generic-tslib
Qt6 Gui generic input plugin for TSlib (touchscreen panel events).

%description -n Qt6Gui-generic-tslib -l pl.UTF-8
Ogólna wtyczka wejścia Qt6 Gui z TSlib (zdarzeń z paneli dotykowych).

%package -n Qt6Gui-generic-tuiotouch
Summary:	Qt6 Gui generic input plugin for TuioTouch
Summary(pl.UTF-8):	Ogólna wtyczka wejścia Qt6 Gui z TuioTouch
Group:		Libraries
Requires:	Qt6Gui = %{version}
Requires:	Qt6Network = %{version}

%description -n Qt6Gui-generic-tuiotouch
Qt6 Gui generic input plugin for TuioTouch.

%description -n Qt6Gui-generic-tuiotouch -l pl.UTF-8
Ogólna wtyczka wejścia Qt6 Gui z TuioTouch.

%package -n Qt6Gui-platform-directfb
Summary:	Qt6 Gui platform plugin for DirectFB
Summary(pl.UTF-8):	Wtyczka platformy Qt6 Gui dla DirectFB
Group:		Libraries
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-platform-directfb
Qt6 Gui platform plugin for DirectFB.

%description -n Qt6Gui-platform-directfb -l pl.UTF-8
Wtyczka platformy Qt6 Gui dla DirectFB.

%package -n Qt6Gui-platform-egl
Summary:	Qt6 Gui platform plugin for minimal EGL
Summary(pl.UTF-8):	Wtyczka platformy Qt6 Gui dla minimalnego EGL
Group:		Libraries
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-platform-egl
Qt6 Gui platform plugin for minimal EGL.

%description -n Qt6Gui-platform-egl -l pl.UTF-8
Wtyczki platformy Qt6 Gui dla minimalnego EGL.

%package -n Qt6Gui-platform-eglfs
Summary:	Qt6 Gui platform plugin and library for EglFs integration layer
Summary(pl.UTF-8):	Wtyczka platformy Qt6 Gui oraz biblioteka warstwy integracyjnej EglFs
Group:		Libraries
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-platform-eglfs
Qt6 Gui platform plugin and library for EglFs integration layer.

%description -n Qt6Gui-platform-eglfs -l pl.UTF-8
Wtyczka platformy Qt6 Gui oraz biblioteka warstwy integracyjnej EglFs.

%package -n Qt6Gui-platform-eglfs-devel
Summary:	Development files for Qt6 EglFs integration layer
Summary(pl.UTF-8):	Pliki programistyczne warstwy integracyjnej Qt6 EglFs
Group:		Development/Libraries
Requires:	Qt6Gui-platform-eglfs = %{version}

%description -n Qt6Gui-platform-eglfs-devel
Development files for Qt6 EglFs integration layer.

%description -n Qt6Gui-platform-eglfs-devel -l pl.UTF-8
Pliki programistyczne warstwy integracyjnej Qt6 EglFs.

%package -n Qt6Gui-platform-eglfs-kms
Summary:	Qt6 EglFs integration plugin for KMS
Summary(pl.UTF-8):	Wtyczka integracji Qt6 EglFs dla KMS
Group:		Libraries
Requires:	Qt6Gui-platform-eglfs = %{version}

%description -n Qt6Gui-platform-eglfs-kms
Qt6 EglFs integration plugin for KMS.

%description -n Qt6Gui-platform-eglfs-kms -l pl.UTF-8
Wtyczka integracji Qt6 EglFs dla KMS.

%package -n Qt6Gui-platform-eglfs-kms-devel
Summary:	Development files for Qt6 EglFs integration plugin for KMS
Summary(pl.UTF-8):	Pliki programistyczne dla wtyczki integracji Qt6 EglFs dla KMS
Group:		Libraries
Requires:	Qt6Gui-platform-eglfs = %{version}

%description -n Qt6Gui-platform-eglfs-kms-devel
Qt6 EglFs integration plugin for KMS - development files.

%description -n Qt6Gui-platform-eglfs-kms-devel -l pl.UTF-8
Wtyczka integracji Qt6 EglFs dla KMS - pliki programistyczne.

%package -n Qt6Gui-platform-eglfs-x11
Summary:	Qt6 EglFs integration plugin for X11
Summary(pl.UTF-8):	Wtyczka integracji Qt6 EglFs dla X11
Group:		Libraries
Requires:	Qt6Gui-platform-eglfs = %{version}

%description -n Qt6Gui-platform-eglfs-x11
Qt6 EglFs integration plugin for X11.

%description -n Qt6Gui-platform-eglfs-x11 -l pl.UTF-8
Wtyczka integracji Qt6 EglFs dla X11.

%package -n Qt6Gui-platform-linuxfb
Summary:	Qt6 Gui platform plugin for Linux FrameBuffer
Summary(pl.UTF-8):	Wtyczka platformy Qt6 Gui dla linuksowego framebuffera
Group:		Libraries
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-platform-linuxfb
Qt6 Gui platform plugin for Linux FrameBuffer.

%description -n Qt6Gui-platform-linuxfb -l pl.UTF-8
Wtyczki platformy Qt6 Gui dla linuxksowego framebuffera.

%package -n Qt6Gui-platform-vnc
Summary:	Qt6 Gui platform plugin and library for VNC integration layer
Summary(pl.UTF-8):	Wtyczka platformy Qt6 Gui oraz biblioteka warstwy integracyjnej VNC
Group:		Libraries
Requires:	Qt6DBus = %{version}
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-platform-vnc
Qt6 Gui platform plugin and library for VNC integration layer.

%description -n Qt6Gui-platform-vnc -l pl.UTF-8
Wtyczka platformy Qt6 Gui oraz biblioteka warstwy integracyjnej VNC.

%package -n Qt6Gui-platform-vnc-devel
Summary:	Development files for Qt6 VNC integration layer
Summary(pl.UTF-8):	Pliki programistyczne warstwy integracyjnej Qt6 VNC
Group:		Development/Libraries

%description -n Qt6Gui-platform-vnc-devel
Development files for Qt6 VNC integration layer.

%description -n Qt6Gui-platform-vnc-devel -l pl.UTF-8
Pliki programistyczne warstwy integracyjnej Qt6 VNC.

%package -n Qt6Gui-platform-xcb
Summary:	Qt6 Gui platform plugin and library for XcbQpa integration layer
Summary(pl.UTF-8):	Wtyczka platformy Qt6 Gui oraz biblioteka warstwy integracyjnej XcbQpa
Group:		Libraries
Requires:	Qt6DBus = %{version}
Requires:	Qt6Gui = %{version}
Requires:	libxcb >= 1.10
Requires:	xcb-util-cursor >= 0.1.1
Requires:	xorg-lib-libxkbcommon-x11 >= 0.9.0

%description -n Qt6Gui-platform-xcb
Qt6 Gui platform plugin and library for XcbQpa integration layer.

%description -n Qt6Gui-platform-xcb -l pl.UTF-8
Wtyczka platformy Qt6 Gui oraz biblioteka warstwy integracyjnej
XcbQpa.

%package -n Qt6Gui-platform-xcb-devel
Summary:	Development files for Qt6 XcbQpa integration layer
Summary(pl.UTF-8):	Pliki programistyczne warstwy integracyjnej Qt6 XcbQpa
Group:		Development/Libraries
Requires:	Qt6Gui-platform-eglfs = %{version}

%description -n Qt6Gui-platform-xcb-devel
Development files for Qt6 XcbQpa integration layer.

%description -n Qt6Gui-platform-xcb-devel -l pl.UTF-8
Pliki programistyczne warstwy integracyjnej Qt6 XcbQpa.

%package -n Qt6Gui-platform-xcb-egl
Summary:	Qt6 XcbQpa integration plugin for EGL
Summary(pl.UTF-8):	Wtyczka integracji Qt6 XcbQpa dla EGL
Group:		Libraries
Requires:	Qt6Gui-platform-xcb = %{version}

%description -n Qt6Gui-platform-xcb-egl
Qt6 XcbQpa integration plugin for EGL.

%description -n Qt6Gui-platform-xcb-egl -l pl.UTF-8
Wtyczka integracji Qt6 XcbQpa dla EGL.

%package -n Qt6Gui-platform-xcb-glx
Summary:	Qt6 XcbQpa integration plugin for GLX
Summary(pl.UTF-8):	Wtyczka integracji Qt6 XcbQpa dla GLX
Group:		Libraries
Requires:	Qt6Gui-platform-xcb = %{version}

%description -n Qt6Gui-platform-xcb-glx
Qt6 XcbQpa integration plugin for GLX.

%description -n Qt6Gui-platform-xcb-glx -l pl.UTF-8
Wtyczka integracji Qt6 XcbQpa dla GLX.

%package -n Qt6Gui-platformtheme-gtk3
Summary:	Qt6 Gui platform theme plugin for GTK+ 3.x
Summary(pl.UTF-8):	Wtyczka motywów platform Qt6 Gui dla GTK+ 3.x
Group:		Libraries
Requires:	Qt6Gui = %{version}

%description -n Qt6Gui-platformtheme-gtk3
Qt6 Gui platform theme plugin for GTK+ 3.x.

%description -n Qt6Gui-platformtheme-gtk3 -l pl.UTF-8
Wtyczka motywów platform Qt6 Gui dla GTK+ 3.x.

%package -n Qt6Gui-platformtheme-xdgdesktopportal
Summary:	Qt6 Gui platform theme plugin for xdg-desktop-portal
Summary(pl.UTF-8):	Wtyczka motywów platform Qt6 Gui dla xdg-desktop-portal
Group:		Libraries
Requires:	Qt6Gui = %{version}
Requires:	harfbuzz >= 1.6.0

%description -n Qt6Gui-platformtheme-xdgdesktopportal
Qt6 Gui platform theme plugin for xdg-desktop-portal.

%description -n Qt6Gui-platformtheme-xdgdesktopportal -l pl.UTF-8
Wtyczka motywów platform Qt6 Gui dla xdg-desktop-portal.

%package -n Qt6Gui-devel
Summary:	Qt6 Gui library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Gui - pliki programistyczne
Group:		Development/Libraries
Requires:	EGL-devel
Requires:	OpenGL-devel
%{?with_gles:Requires:	OpenGLESv3-devel}
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6DBus-devel = %{version}
Requires:	Qt6Gui = %{version}
Requires:	Vulkan-Loader-devel
Requires:	libpng-devel
Requires:	xorg-lib-libxkbcommon-devel >= 0.9.0

%description -n Qt6Gui-devel
Header files for Qt6 Gui library.

%description -n Qt6Gui-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Gui.

%package -n Qt6InputSupport-devel
Summary:	Qt6 InputSupport library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 InputSupport - pliki programistyczne
Group:		Development/Libraries
# for (subset of) Qt6Core headers
Requires:	Qt6Core-devel = %{version}

%description -n Qt6InputSupport-devel
Qt6 InputSupport library - development files.

%description -n Qt6InputSupport-devel -l pl.UTF-8
Biblioteka Qt6 InputSupport - pliki programistyczne.

%package -n Qt6KmsSupport-devel
Summary:	Qt6 KmsSupport library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 KmsSupport - pliki programistyczne
Group:		Development/Libraries
# for (subset of) Qt6Core headers
Requires:	Qt6Core-devel = %{version}

%description -n Qt6KmsSupport-devel
Qt6 KmsSupport library - development files.

%description -n Qt6KmsSupport-devel -l pl.UTF-8
Biblioteka Qt6 KmsSupport - pliki programistyczne.

%package -n Qt6Network
Summary:	Qt6 Network library
Summary(pl.UTF-8):	Biblioteka Qt6 Network
Group:		Libraries
Requires:	Qt6Core = %{version}
# for bearer plugins (qconnman, qnm):
Requires:	Qt6DBus = %{version}
%requires_ge_to openssl openssl-devel

%description -n Qt6Network
The Qt6 Network library provides classes to make network programming
easier and portable.

%description -n Qt6Network -l pl.UTF-8
Biblioteka Qt6 Network udostępnia klasy czyniące programowanie
sieciowe łatwiejszym i przenośnym.

%package -n Qt6Network-devel
Summary:	Qt6 Network library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Network - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Network = %{version}
%requires_ge openssl-devel

%description -n Qt6Network-devel
Header files for Qt6 Network library.

%description -n Qt6Network-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Network.

%package -n Qt6OpenGL
Summary:	Qt6 OpenGL library
Summary(pl.UTF-8):	Biblioteka Qt6 OpenGL
Group:		Libraries
Requires:	Qt6Core = %{version}
Requires:	Qt6Gui = %{version}
Requires:	Qt6Widgets = %{version}

%description -n Qt6OpenGL
The Qt6 OpenGL library offers classes that make it easy to use OpenGL
in Qt 6 applications.

%description -n Qt6OpenGL -l pl.UTF-8
Biblioteka Qt6 OpenGL oferuje klasy ułatwiające wykorzystywanie
OpenGL-a w aplikacjach Qt 6.

%package -n Qt6OpenGL-devel
Summary:	Qt6 OpenGL library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 OpenGL - pliki programistyczne
Group:		Development/Libraries
Requires:	OpenGL-devel
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Gui-devel = %{version}
Requires:	Qt6OpenGL = %{version}
Requires:	Qt6Widgets-devel = %{version}

%description -n Qt6OpenGL-devel
Header files for Qt6 OpenGL library.

%description -n Qt6OpenGL-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 OpenGL.

%package -n Qt6PrintSupport
Summary:	Qt6 PrintSupport library
Summary(pl.UTF-8):	Biblioteka Qt6 PrintSupport
Group:		Libraries
Requires:	Qt6Core = %{version}
Requires:	Qt6Gui = %{version}
Requires:	Qt6Widgets = %{version}
%{?with_cups:Requires:	cups-lib >= 1.4}

%description -n Qt6PrintSupport
The Qt6 PrintSupport library provides classes to make printing easier
and portable.

%description -n Qt6PrintSupport -l pl.UTF-8
Biblioteka Qt6 PrintSupport udostępnia klasy czyniące drukowanie
łatwiejszym i bardziej przenośnym.

%package -n Qt6PrintSupport-devel
Summary:	Qt6 PrintSupport library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 PrintSupport - pliki programistyczne
Group:		Development/Libraries
Requires:	OpenGL-devel
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Gui-devel = %{version}
Requires:	Qt6PrintSupport = %{version}
Requires:	Qt6Widgets-devel = %{version}
# Qt6PrintSupportDependencies.cmake does find_dependency(Cups) as required
%{?with_cups:Requires:	cups-devel >= 1.4}

%description -n Qt6PrintSupport-devel
Header files for Qt6 PrintSupport library.

%description -n Qt6PrintSupport-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 PrintSupport.

%package -n Qt6Sql
Summary:	Qt6 Sql library
Summary(pl.UTF-8):	Biblioteka Qt6 Sql
Group:		Libraries
Requires:	Qt6Core = %{version}
Obsoletes:	Qt6Sql-sqldriver-tds < 6.7.2-4

%description -n Qt6Sql
The Qt6 Sql library provides a driver layer, SQL API layer, and a user
interface layer for SQL databases.

%description -n Qt6Sql -l pl.UTF-8
Biblioteka Qt6 Sql udostępnia warstwę sterowników, warstwę API SQL
oraz warstwę interfejsu użytkownika dla baz danych SQL.

%package -n Qt6Sql-devel
Summary:	Qt6 Sql library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Sql - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-devel
Header files for Qt6 Sql library.

%description -n Qt6Sql-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Sql.

%package -n Qt6Sql-sqldriver-db2
Summary:	Qt6 Sql driver for IBM DB2 database
Summary(pl.UTF-8):	Sterownik Qt6 Sql dla bazy danych IBM DB2
Group:		Libraries
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-sqldriver-db2
Qt6 Sql driver for IBM DB2 database.

%description -n Qt6Sql-sqldriver-db2 -l pl.UTF-8
Sterownik Qt6 Sql dla bazy danych IBM DB2.

%package -n Qt6Sql-sqldriver-ibase
Summary:	Qt6 Sql driver for Firebird/InterBase database
Summary(pl.UTF-8):	Sterownik Qt6 Sql dla bazy danych Firebird/InterBase
Group:		Libraries
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-sqldriver-ibase
Qt6 Sql driver for Firebird/InterBase database.

%description -n Qt6Sql-sqldriver-ibase -l pl.UTF-8
Sterownik Qt6 Sql dla bazy danych Firebird/InterBase.

%package -n Qt6Sql-sqldriver-sqlite3
Summary:	Qt6 Sql driver for SQLite 3.x database
Summary(pl.UTF-8):	Sterownik Qt6 Sql dla bazy danych SQLite 3.x
Group:		Libraries
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-sqldriver-sqlite3
Qt6 Sql driver for SQLite 3.x database.

%description -n Qt6Sql-sqldriver-sqlite3 -l pl.UTF-8
Sterownik Qt6 Sql dla bazy danych SQLite 3.x.

%package -n Qt6Sql-sqldriver-mysql
Summary:	Qt6 Sql driver for MySQL database
Summary(pl.UTF-8):	Sterownik Qt6 Sql dla bazy danych MySQL
Group:		Libraries
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-sqldriver-mysql
Qt6 Sql driver for MySQL database.

%description -n Qt6Sql-sqldriver-mysql -l pl.UTF-8
Sterownik Qt6 Sql dla bazy danych MySQL.

%package -n Qt6Sql-sqldriver-oci
Summary:	Qt6 Sql driver for Oracle database (using OCI interface)
Summary(pl.UTF-8):	Sterownik Qt6 Sql dla bazy danych Oracle (wykorzystujący interfejs OCI)
Group:		Libraries
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-sqldriver-oci
Qt6 Sql driver for Oracle database (using OCI interface).

%description -n Qt6Sql-sqldriver-oci -l pl.UTF-8
Sterownik Qt6 Sql dla bazy danych Oracle (wykorzystujący interfejs
OCI).

%package -n Qt6Sql-sqldriver-odbc
Summary:	Qt6 Sql driver for ODBC databases
Summary(pl.UTF-8):	Sterownik Qt6 Sql dla baz danych ODBC
Group:		Libraries
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-sqldriver-odbc
Qt6 Sql driver for ODBC databases.

%description -n Qt6Sql-sqldriver-odbc -l pl.UTF-8
Sterownik Qt6 Sql dla baz danych ODBC.

%package -n Qt6Sql-sqldriver-pgsql
Summary:	Qt6 Sql driver for PostgreSQL database
Summary(pl.UTF-8):	Sterownik Qt6 Sql dla bazy danych PostgreSQL
Group:		Libraries
Requires:	Qt6Sql = %{version}

%description -n Qt6Sql-sqldriver-pgsql
Qt6 Sql driver for PostgreSQL database.

%description -n Qt6Sql-sqldriver-pgsql -l pl.UTF-8
Sterownik Qt6 Sql dla bazy danych PostgreSQL.

%package -n Qt6Test
Summary:	Qt6 Test library
Summary(pl.UTF-8):	Biblioteka Qt6 Test
Group:		Libraries
Requires:	Qt6Core = %{version}

%description -n Qt6Test
The Qt6 Test library provides classes for unit testing Qt 6
applications and libraries.

%description -n Qt6Test -l pl.UTF-8
Biblioteka Qt6 Test udostępnia klasy do testów jednostkowych aplikacji
oraz bibliotek Qt 6.

%package -n Qt6Test-devel
Summary:	Qt6 Test library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Test - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Test = %{version}

%description -n Qt6Test-devel
Header files for Qt6 Test library.

%description -n Qt6Test-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Test.

%package -n Qt6WaylandClient
Summary:	The Qt6 WaylandClient library
Summary(pl.UTF-8):	Biblioteka Qt6 WaylandClient
Group:		Libraries
# WaylandClient: Core Gui, wayland[client,cursor] libxkbcommon
Requires:	Qt6Core = %{version}
Requires:	Qt6DBus = %{version}
Requires:	Qt6Gui = %{version}
Requires:	Qt6Wayland = %{version}
Requires:	wayland >= 1.15
Requires:	xorg-lib-libxkbcommon >= 0.9.0
# plugins/wayland-shell-integration/libwl-shell-plugin.so requires libQt6WlShellIntegration.so.6 [TODO: verify packaging]
Requires:	Qt6WaylandCompositor = %{version}

%description -n Qt6WaylandClient
Qt6 WaylandClient library enables Qt applications to be run as Wayland
clients.

%description -n Qt6WaylandClient -l pl.UTF-8
Biblioteka Qt6 WaylandClient pozwala na uruchamianie aplikacji Qt jako
klientów Wayland.

%package -n Qt6WaylandClient-devel
Summary:	Qt6 WaylandClient library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 WaylandClient - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6DBus-devel = %{version}
Requires:	Qt6Gui-devel = %{version}
Requires:	Qt6Wayland-devel = %{version}
Requires:	Qt6WaylandClient = %{version}
Requires:	wayland-devel >= 1.4.0
Requires:	xorg-lib-libxkbcommon-devel >= 0.9.0

%description -n Qt6WaylandClient-devel
Qt6 WaylandClient library - development files.

%description -n Qt6WaylandClient-devel -l pl.UTF-8
Biblioteka Qt6 WaylandClient - pliki programistyczne.

%package -n Qt6Widgets
Summary:	Qt6 Widgets library
Summary(pl.UTF-8):	Biblioteka Qt6 Widgets
Group:		X11/Libraries
Requires:	Qt6Core = %{version}
Requires:	Qt6Gui = %{version}

%description -n Qt6Widgets
The Qt6 Widgets library extends Qt 6 GUI with C++ widget
functionality.

%description -n Qt6Widgets -l pl.UTF-8
Biblioteka Qt6 Widgets rozszerza graficzny interfejs Qt 6 o
funkcjonalność widgetów C++.

%package -n Qt6Widgets-devel
Summary:	Qt6 Widgets library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Widgets - pliki programistyczne
Group:		X11/Development/Libraries
Requires:	OpenGL-devel
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Gui-devel = %{version}
Requires:	Qt6Widgets = %{version}
Requires:	xorg-lib-libX11-devel
Requires:	xorg-lib-libXext-devel

%description -n Qt6Widgets-devel
Header files for Qt6 Widgets library.

%description -n Qt6Widgets-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Widgets.

%package -n Qt6Xml
Summary:	Qt6 Xml library
Summary(pl.UTF-8):	Biblioteka Qt6 Xml
Group:		Libraries
Requires:	Qt6Core = %{version}

%description -n Qt6Xml
The Qt6 Xml library provides C++ implementations of the SAX and DOM
standards for XML.

%description -n Qt6Xml -l pl.UTF-8
Biblioteka Qt6 Xml udostępnia implementację w C++ standardów SAX oraz
DOM dla formatu XML.

%package -n Qt6Xml-devel
Summary:	Qt6 Xml library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 Xml - pliki programistyczne
Group:		Development/Libraries
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Xml = %{version}

%description -n Qt6Xml-devel
Header files for Qt6 Xml library.

%description -n Qt6Xml-devel -l pl.UTF-8
Pliki nagłówkowe biblioteki Qt6 Xml.

%package -n qt6-doc-common
Summary:	Common part of Qt6 documentation
Summary(pl.UTF-8):	Część wspólna dokumentacji do Qt6
Group:		Documentation
BuildArch:	noarch

%description -n qt6-doc-common
Common part of Qt6 documentation, global for all components.

%description -n qt6-doc-common -l pl.UTF-8
Część wspólna dokumentacji do Qt6 ("global", dla wszystkich
elementów).

%package doc
Summary:	Qt6 application framework base components documentation in HTML format
Summary(pl.UTF-8):	Dokumentacja podstawowych komponentów szkieletu aplikacji Qt6 w formacie HTML
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description doc
Qt6 application framework base components documentation in HTML
format.

%description doc -l pl.UTF-8
Dokumentacja podstawowych komponentów szkieletu aplikacji Qt6 w
formacie HTML.

%package doc-qch
Summary:	Qt6 application framework base components documentation in QCH format
Summary(pl.UTF-8):	Dokumentacja podstawowych komponentów szkieletu aplikacji Qt6 w formacie QCH
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description doc-qch
Qt6 application framework base components documentation in QCH format.

%description doc-qch -l pl.UTF-8
Dokumentacja podstawowych komponentów szkieletu aplikacji Qt6 w
formacie QCH.

%package examples
Summary:	Examples for Qt6 application framework base components
Summary(pl.UTF-8):	Przykłady do podstawowych komponentów szkieletu aplikacji Qt6
Group:		X11/Development/Libraries
BuildArch:	noarch

%description examples
Examples for Qt6 application framework base components.

%description examples -l pl.UTF-8
Przykłady do podstawowych komponentów szkieletu aplikacji Qt6.

%package -n qt6-build
Summary:	Qt6 build tools
Summary(pl.UTF-8):	Narzędzia do budowania dla Qt6
Group:		Development/Tools
Provides:	qt6-qmake = %{version}-%{release}
Requires:	Qt6Core = %{version}
Requires:	Qt6DBus = %{version}

%description -n qt6-build
This package includes the Qt resource compiler (rcc), meta objects
compiler (moc), user interface compiler (uic) etc.

%description -n qt6-build -l pl.UTF-8
Ten pakiet zawiera kompilator zasobów Qt (rcc), kompilator
metaobiektów (moc), kompilator interfejsów użytkownika (uic) i podobne
narzędzia.

%prep
%setup -q -n qtbase-everywhere-src-%{version}
%patch -P0 -p2
%patch -P3 -p2
%patch -P4 -p2

%{__sed} -i -e 's,usr/X11R6/,usr/,g' mkspecs/linux-g++-64/qmake.conf

# change QMAKE FLAGS to build
%{__sed} -i -e '
	s|^\(QMAKE_CC *\)=.*gcc|\1= %{__cc}|;
	s|^\(QMAKE_CXX *\)=.*g++|\1= %{__cxx}|;
	' mkspecs/common/g++-base.conf
%{__sed} -i -e '
	s|^\(QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO *\)+=.*|\1+= %{rpmcppflags} %{rpmcflags} -g|;
	s|^\(QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO *\)+=.*|\1+= %{rpmcppflags} %{rpmcxxflags} -g|;
	s|^\(QMAKE_CFLAGS_RELEASE *\)+=.*|\1+= %{rpmcppflags} %{rpmcflags}|;
	s|^\(QMAKE_CXXFLAGS_RELEASE *\)+=.*|\1+= %{rpmcppflags} %{rpmcxxflags}|;
	s|^\(QMAKE_CFLAGS_DEBUG *\)+=.*|\1+= %{debugcflags}|;
	s|^\(QMAKE_CXXFLAGS_DEBUG *\)+=.*|\1+= %{debugcflags}|;
	s|^\(QMAKE_LFLAGS *\)+=.*|\1+= %{rpmldflags}|;
	' mkspecs/common/gcc-base.conf

# define QMAKE_STRIP to true, so we get useful -debuginfo pkgs
%{__sed} -i -e '
	s|^\(QMAKE_STRIP *\)=.*|\1= :|;
	s|^\(QMAKE_STRIPFLAGS_LIB *\)+=.*|\1+= :|;
	' mkspecs/common/linux.conf

%{__sed} -E -i -e '1s,#!\s*/usr/bin/env\s+python3(\s|$),#!%{__python3}\1,' \
	mkspecs/features/uikit/devices.py \
	util/testrunner/qt-testrunner.py

%build
# Make sure arg-less sub-invocations will follow our parallel build setting
export CMAKE_BUILD_PARALLEL_LEVEL="%__jobs"
%{?with_samurai:export SAMUFLAGS="%{_smp_mflags}"}
export VERBOSE=1

# We're using samurai instead of ninja because the latter
# cannot be told what command line flags to use globally
%cmake -B build \
	-GNinja \
	%{?with_ibmdb2:-DDB2_INCLUDE_DIR=%{_libdir}/clidriver/include} \
	-DBUILD_SHARED_LIBS=ON \
	-DBUILD_WITH_PCH=%{__ON_OFF pch} \
	-DBUILD_qtwebengine=OFF \
	%{?with_samurai:-DCMAKE_MAKE_PROGRAM:FILEPATH=/usr/bin/samu} \
	-DCMAKE_INSTALL_PREFIX=%{_prefix} \
	-DINSTALL_ARCHDATADIR=%{qt6dir} \
	-DINSTALL_BINDIR=%{qt6dir}/bin \
	-DINSTALL_LIBDIR=%{_libdir} \
	-DINSTALL_LIBEXECDIR=%{qt6dir}/libexec \
	-DINSTALL_DATADIR=%{_datadir}/qt6 \
	-DINSTALL_DOCDIR=%{_docdir}/qt6-doc \
	-DINSTALL_INCLUDEDIR=%{_includedir}/qt6 \
	-DINSTALL_EXAMPLESDIR=%{_examplesdir}/qt6 \
	-DINSTALL_MKSPECSDIR=%{qt6dir}/mkspecs \
	-DINSTALL_PLUGINSDIR=%{qt6dir}/plugins \
	-DINSTALL_QMLDIR=%{qt6dir}/qml \
	-DINSTALL_SYSCONFDIR=%{_sysconfdir}/qt6 \
	-DINSTALL_TRANSLATIONSDIR=%{_datadir}/qt6/translations \
	%{?with_samurai:-DNinja_EXECUTABLE:FILEPATH=/usr/bin/samu} \
	%{?with_oci:-DOracle_INCLUDE_DIR=%{_includedir}/oracle/client} \
	-DQT_BUILD_EXAMPLES=OFF \
	-DQT_DISABLE_RPATH=TRUE \
	-DQT_FEATURE_accessibility=ON \
	-DQT_FEATURE_avx2=%{__ON_OFF avx2} \
	-DQT_FEATURE_avx=%{__ON_OFF avx} \
	-DQT_FEATURE_cups=%{__ON_OFF cups} \
	-DQT_FEATURE_dbus_linked=ON \
	-DQT_FEATURE_directfb=%{__ON_OFF directfb} \
	-DQT_FEATURE_eglfs=%{__ON_OFF egl} \
	-DQT_FEATURE_enable_new_dtags=ON \
	-DQT_FEATURE_fontconfig=ON \
	-DQT_FEATURE_glib=ON \
	-DQT_FEATURE_gtk3=%{__ON_OFF gtk} \
	-DQT_FEATURE_icu=ON \
	-DQT_FEATURE_journald=%{__ON_OFF systemd} \
	-DQT_FEATURE_kms=%{__ON_OFF kms} \
	-DQT_FEATURE_libinput=%{__ON_OFF libinput} \
	-DQT_FEATURE_opengl_desktop=%{__ON_OFF opengl_desktop} \
	-DQT_FEATURE_opengles2=%{__ON_OFF gles} \
	-DQT_FEATURE_openssl_linked=ON \
	-DQT_FEATURE_qml_jit=%{__ON_OFF qml_jit} \
	-DQT_FEATURE_quick3dxr_openxr=%{__ON_OFF openxr} \
	-DQT_FEATURE_reduce_relocations=%{__ON_OFF red_reloc} \
	-DQT_FEATURE_relocatable=OFF \
	-DQT_FEATURE_rpath=OFF \
	-DQT_FEATURE_separate_debug_info=OFF \
	-DQT_FEATURE_sql_db2=%{__ON_OFF ibmdb2} \
	-DQT_FEATURE_sql_ibase=%{__ON_OFF ibase} \
	-DQT_FEATURE_sql_mysql=%{__ON_OFF mysql} \
	-DQT_FEATURE_sql_oci=%{__ON_OFF oci} \
	-DQT_FEATURE_sql_odbc=%{__ON_OFF odbc} \
	-DQT_FEATURE_sql_psql=%{__ON_OFF pgsql} \
	-DQT_FEATURE_sql_sqlite=%{__ON_OFF sqlite3} \
	-DQT_FEATURE_sse2=%{__ON_OFF sse2} \
	-DQT_FEATURE_sse3=%{__ON_OFF sse3} \
	-DQT_FEATURE_sse4_1=%{__ON_OFF sse41} \
	-DQT_FEATURE_sse4_2=%{__ON_OFF sse42} \
	-DQT_FEATURE_ssse3=%{__ON_OFF ssse3} \
	-DQT_FEATURE_statx=%{__ON_OFF statx} \
	-DQT_FEATURE_system_doubleconversion=ON \
	-DQT_FEATURE_system_freetype=ON \
	-DQT_FEATURE_system_harfbuzz=ON \
	-DQT_FEATURE_system_jpeg=ON \
	-DQT_FEATURE_system_libjpeg=ON \
	-DQT_FEATURE_system_libpng=ON \
	%{?with_openxr:-DQT_FEATURE_system_openxr=ON} \
	-DQT_FEATURE_system_pcre2=ON \
	-DQT_FEATURE_system_png=ON \
	-DQT_FEATURE_system_sqlite=ON \
	-DQT_FEATURE_system_zlib=ON \
	-DQT_FEATURE_tslib=%{__ON_OFF tslib} \
	-DQT_FEATURE_use_gold_linker=ON \
	-DQT_FEATURE_xcb=ON \
	-DQT_FEATURE_xcb_sm=ON \
	-DQT_FEATURE_xkbcommon=ON \
	-DQT_GENERATE_SBOM:BOOL=OFF

LD_LIBRARY_PATH=$(pwd)/build/%{_lib}${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}} \
%{__cmake} --build build --verbose %{_smp_mflags}

%if %{with doc}
#export QT_PLUGIN_PATH="$(pwd)/build/%{_lib}/qt6/plugins"
%{__cmake} --build build --target docs --verbose %{_smp_mflags}
%endif

%install
rm -rf $RPM_BUILD_ROOT
install -d $RPM_BUILD_ROOT{%{_sysconfdir}/qt6,%{_bindir},%{_pkgconfigdir},%{qt6dir}/libexec}

# for QtSolutions (qtlockedfile, qtsingleapplication, etc)
install -d $RPM_BUILD_ROOT%{_includedir}/qt6/QtSolutions

DESTDIR=$RPM_BUILD_ROOT %{__cmake} --install build/

%if %{with doc}
DESTDIR=$RPM_BUILD_ROOT %{__cmake} --build build/ --target install_docs

# qtopenapi component not built yet (TODO)
%{__rm} -r $RPM_BUILD_ROOT%{_docdir}/qt6-doc/qtopenapi
%{__rm} $RPM_BUILD_ROOT%{_docdir}/qt6-doc/qtopenapi.qch

# junk
%{__rm} -r $RPM_BUILD_ROOT%{qt6dir}/mkspecs/qtdoc_dummy_file.txt
%endif

# test libraries, not needed?
# - Qt6TestInternalsPrivate
%{__rm} -r $RPM_BUILD_ROOT%{_libdir}/cmake/Qt6TestInternalsPrivate
%{__rm} $RPM_BUILD_ROOT%{_libdir}/qt6/mkspecs/modules/qt_lib_testinternals_private.pri
%{__rm} $RPM_BUILD_ROOT%{_libdir}/qt6/modules/TestInternalsPrivate.json

# internal files?
%{__rm} $RPM_BUILD_ROOT%{_libdir}/qt6/mkspecs/REUSE.toml
%{__rm} $RPM_BUILD_ROOT%{_libdir}/qt6/mkspecs/modules/README
%{__rm} $RPM_BUILD_ROOT%{_datadir}/qt6/json_schema/modules.json

# non-linux
%{__rm} $RPM_BUILD_ROOT%{qt6dir}/libexec/qt-android-runner.py

# external plugins loaded from qtbase libs
install -d $RPM_BUILD_ROOT%{qt6dir}/plugins/{iconengines,webview}

# kill unnecessary -L%{_libdir} from *.prl, *.pc
%{__sed} -i -e "s,-L%{_libdir} \?,,g" \
	$RPM_BUILD_ROOT%{_libdir}/*.prl \
	$RPM_BUILD_ROOT%{_pkgconfigdir}/*.pc

# symlinks in system bin dir
cd $RPM_BUILD_ROOT%{_bindir}
for prog in \
qdbuscpp2xml \
qdbusxml2cpp \
qmake \
qt-cmake \
qtpaths \
; do
	ln -sf ../%{_lib}/qt6/bin/${prog} ${prog}-qt6
done
for prog in \
moc \
qlalr \
rcc \
uic \
; do
	ln -sf ../%{_lib}/qt6/libexec/${prog} ${prog}-qt6
done
cd -

install -d $RPM_BUILD_ROOT%{_examplesdir}/qt6
for dir in qt* ; do
	[ -d $dir/examples ] || continue
	mkdir -p $RPM_BUILD_ROOT%{_examplesdir}/qt6/$dir
	cp -a $dir/examples/* $RPM_BUILD_ROOT%{_examplesdir}/qt6/$dir/
done

# find_lang --with-qm supports only PLD qt3/qt4 specific %{_localedir}/*/LC_MESSAGES layout
find_qt6_qm()
{
	name="$1"
	find $RPM_BUILD_ROOT%{_datadir}/qt6/translations -name "${name}_*.qm" | \
		sed -e "s:^$RPM_BUILD_ROOT::" \
		    -ne 's:\(.*/'$name'_\)\([a-z][a-z][a-z]\?\)\(_[A-Z][A-Z]\)\?\(\.qm\)$:%lang(\2\3) \1\2\3\4:p'
}

echo '%defattr(644,root,root,755)' > qtbase.lang
%if %{with doc}
find_qt6_qm qt >> qtbase.lang
find_qt6_qm qtbase >> qtbase.lang
%endif

install -d $RPM_BUILD_ROOT%{qt6dir}/plugins/styles

%clean
rm -rf $RPM_BUILD_ROOT

%post	-n Qt6Concurrent -p /sbin/ldconfig
%postun	-n Qt6Concurrent -p /sbin/ldconfig

%post	-n Qt6Core -p /sbin/ldconfig
%postun	-n Qt6Core -p /sbin/ldconfig

%post	-n Qt6DBus -p /sbin/ldconfig
%postun	-n Qt6DBus -p /sbin/ldconfig

%post	-n Qt6Gui -p /sbin/ldconfig
%postun	-n Qt6Gui -p /sbin/ldconfig

%post	-n Qt6Gui-platform-eglfs -p /sbin/ldconfig
%postun	-n Qt6Gui-platform-eglfs -p /sbin/ldconfig

%post	-n Qt6Gui-platform-eglfs-kms -p /sbin/ldconfig
%postun	-n Qt6Gui-platform-eglfs-kms -p /sbin/ldconfig

%post	-n Qt6Gui-platform-xcb -p /sbin/ldconfig
%postun	-n Qt6Gui-platform-xcb -p /sbin/ldconfig

%post	-n Qt6Network -p /sbin/ldconfig
%postun	-n Qt6Network -p /sbin/ldconfig

%post	-n Qt6OpenGL -p /sbin/ldconfig
%postun	-n Qt6OpenGL -p /sbin/ldconfig

%post	-n Qt6PrintSupport -p /sbin/ldconfig
%postun	-n Qt6PrintSupport -p /sbin/ldconfig

%post	-n Qt6Sql -p /sbin/ldconfig
%postun	-n Qt6Sql -p /sbin/ldconfig

%post	-n Qt6Test -p /sbin/ldconfig
%postun	-n Qt6Test -p /sbin/ldconfig

%post	-n Qt6WaylandClient -p /sbin/ldconfig
%postun	-n Qt6WaylandClient -p /sbin/ldconfig

%post	-n Qt6Widgets -p /sbin/ldconfig
%postun	-n Qt6Widgets -p /sbin/ldconfig

%post	-n Qt6Xml -p /sbin/ldconfig
%postun	-n Qt6Xml -p /sbin/ldconfig

%files -n Qt6Concurrent
%defattr(644,root,root,755)
%{_libdir}/libQt6Concurrent.so.*.*.*
%ghost %{_libdir}/libQt6Concurrent.so.6

%files -n Qt6Concurrent-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6Concurrent.so
%{_libdir}/libQt6Concurrent.prl
%{_includedir}/qt6/QtConcurrent
%{_pkgconfigdir}/Qt6Concurrent.pc
%{_libdir}/cmake/Qt6Concurrent
%{qt6dir}/metatypes/qt6concurrent_metatypes.json
%{qt6dir}/mkspecs/modules/qt_lib_concurrent.pri
%{qt6dir}/modules/Concurrent.json

%files -n Qt6Core -f qtbase.lang
%defattr(644,root,root,755)
%{_libdir}/libQt6Core.so.*.*.*
%ghost %{_libdir}/libQt6Core.so.6
%dir %{_sysconfdir}/qt6
%dir %{qt6dir}
%dir %{qt6dir}/bin
%dir %{qt6dir}/libexec
%dir %{qt6dir}/mkspecs
%dir %{qt6dir}/mkspecs/modules
%dir %{qt6dir}/modules
%dir %{qt6dir}/plugins
%dir %{_datadir}/qt6
%if %{with doc}
%dir %{_datadir}/qt6/translations
%endif

%files -n Qt6Core-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6Core.so
%{_libdir}/libQt6Core.prl
%dir %{qt6dir}/metatypes
%{qt6dir}/metatypes/qt6core_metatypes.json
%dir %{_includedir}/qt6
%dir %{_includedir}/qt6/QtSolutions
%{_includedir}/qt6/QtCore
%{_pkgconfigdir}/Qt6Core.pc
%{_pkgconfigdir}/Qt6Platform.pc
%{_libdir}/cmake/Qt6
%{_libdir}/cmake/Qt6Core
%{_libdir}/cmake/Qt6CorePrivate
%{_libdir}/cmake/Qt6CoreTools
%{_libdir}/cmake/Qt6HostInfo
%dir %{_libdir}/cmake/Qt6BuildInternals
%{_libdir}/cmake/Qt6BuildInternals/*.cmake
%dir %{_libdir}/cmake/Qt6BuildInternals/StandaloneTests
%attr(755,root,root) %{qt6dir}/libexec/tracegen
%{qt6dir}/mkspecs/modules/qt_lib_core.pri
%{qt6dir}/mkspecs/modules/qt_lib_core_private.pri
%{qt6dir}/modules/Core.json

%files -n Qt6DBus
%defattr(644,root,root,755)
%{_libdir}/libQt6DBus.so.*.*.*
%ghost %{_libdir}/libQt6DBus.so.6

%files -n Qt6DBus-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6DBus.so
%{_libdir}/libQt6DBus.prl
%{_includedir}/qt6/QtDBus
%{_pkgconfigdir}/Qt6DBus.pc
%{_libdir}/cmake/Qt6DBus
%{_libdir}/cmake/Qt6DBusPrivate
%{_libdir}/cmake/Qt6DBusTools
%{qt6dir}/metatypes/qt6dbus_metatypes.json
%{qt6dir}/mkspecs/modules/qt_lib_dbus.pri
%{qt6dir}/mkspecs/modules/qt_lib_dbus_private.pri
%{qt6dir}/modules/DBus.json

%files -n Qt6DeviceDiscoverySupport-devel
%defattr(644,root,root,755)
%{_includedir}/qt6/QtDeviceDiscoverySupport
%{_libdir}/libQt6DeviceDiscoverySupport.a
%{_libdir}/libQt6DeviceDiscoverySupport.prl
%{_libdir}/cmake/Qt6DeviceDiscoverySupportPrivate
%{qt6dir}/mkspecs/modules/qt_lib_devicediscovery_support_private.pri
%{qt6dir}/modules/DeviceDiscoverySupportPrivate.json
%{qt6dir}/metatypes/qt6devicediscoverysupportprivate_metatypes.json

%files -n Qt6FbSupport-devel
%defattr(644,root,root,755)
%{_includedir}/qt6/QtFbSupport
%{_libdir}/libQt6FbSupport.a
%{_libdir}/libQt6FbSupport.prl
%{_libdir}/cmake/Qt6FbSupportPrivate
%{qt6dir}/mkspecs/modules/qt_lib_fb_support_private.pri
%{qt6dir}/modules/FbSupportPrivate.json
%{qt6dir}/metatypes/qt6fbsupportprivate_metatypes.json

%files -n Qt6Gui
%defattr(644,root,root,755)
%{_libdir}/libQt6Gui.so.*.*.*
%ghost %{_libdir}/libQt6Gui.so.6
# loaded from src/gui/kernel/qgenericpluginfactory.cpp
%dir %{qt6dir}/plugins/generic
%{qt6dir}/plugins/generic/libqevdevkeyboardplugin.so
%{qt6dir}/plugins/generic/libqevdevmouseplugin.so
%{qt6dir}/plugins/generic/libqevdevtabletplugin.so
%{qt6dir}/plugins/generic/libqevdevtouchplugin.so
# loaded from src/gui/image/qicon.cpp
%dir %{qt6dir}/plugins/iconengines
# loaded from src/gui/image/qimage{reader,writer}.cpp
%dir %{qt6dir}/plugins/imageformats
%{qt6dir}/plugins/imageformats/libqgif.so
%{qt6dir}/plugins/imageformats/libqico.so
#%{qt6dir}/plugins/imageformats/libqicns.so
#%{qt6dir}/plugins/imageformats/libqjp2.so
%{qt6dir}/plugins/imageformats/libqjpeg.so
#%{qt6dir}/plugins/imageformats/libqmng.so
#%{qt6dir}/plugins/imageformats/libqtga.so
#%{qt6dir}/plugins/imageformats/libqtiff.so
#%{qt6dir}/plugins/imageformats/libqwbmp.so
#%{qt6dir}/plugins/imageformats/libqwebp.so
# loaded from src/gui/kernel/qplatforminputcontextfactory.cpp
%dir %{qt6dir}/plugins/platforminputcontexts
%{qt6dir}/plugins/platforminputcontexts/libcomposeplatforminputcontextplugin.so
%{qt6dir}/plugins/platforminputcontexts/libibusplatforminputcontextplugin.so
# loaded from src/gui/kernel/qplatformintegrationfactory.cpp
%dir %{qt6dir}/plugins/platforms
%{qt6dir}/plugins/platforms/libqminimal.so
%{qt6dir}/plugins/platforms/libqoffscreen.so
%{qt6dir}/plugins/platforms/libqvkkhrdisplay.so
# loaded from src/gui/kernel/qplatformthemefactory.cpp
%dir %{qt6dir}/plugins/platformthemes
# common for base -devel and plugin-specific files
%dir %{_libdir}/cmake/Qt6Gui

%if %{with libinput}
%files -n Qt6Gui-generic-libinput
%defattr(644,root,root,755)
%{qt6dir}/plugins/generic/libqlibinputplugin.so
%{_libdir}/cmake/Qt6Gui/Qt6QLibInputPlugin*.cmake
%endif

%if %{with tslib}
%files -n Qt6Gui-generic-tslib
%defattr(644,root,root,755)
%{qt6dir}/plugins/generic/libqtslibplugin.so
%{_libdir}/cmake/Qt6Gui/Qt6QTsLibPlugin*.cmake
%endif

%files -n Qt6Gui-generic-tuiotouch
%defattr(644,root,root,755)
%{qt6dir}/plugins/generic/libqtuiotouchplugin.so
%{_libdir}/cmake/Qt6Gui/Qt6QTuioTouchPlugin*.cmake

%if %{with directfb}
%files -n Qt6Gui-platform-directfb
%defattr(644,root,root,755)
%{qt6dir}/plugins/platforms/libqdirectfb.so
%{_libdir}/cmake/Qt6Gui/Qt6QDirectFbIntegrationPlugin*.cmake
%endif

%if %{with egl}
%files -n Qt6Gui-platform-egl
%defattr(644,root,root,755)
%{qt6dir}/plugins/platforms/libqminimalegl.so
%{_libdir}/cmake/Qt6Gui/Qt6QMinimalEglIntegrationPlugin*.cmake
%endif

%files -n Qt6Gui-platform-eglfs
%defattr(644,root,root,755)
%{_libdir}/libQt6EglFSDeviceIntegration.so.*.*.*
%ghost %{_libdir}/libQt6EglFSDeviceIntegration.so.6
%{qt6dir}/plugins/platforms/libqeglfs.so
%{_libdir}/cmake/Qt6Gui/Qt6QEglFSIntegrationPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QEglFSEmulatorIntegrationPlugin*.cmake
# loaded from src/plugins/platforms/eglfs/qeglfsdeviceintegration.cpp
%dir %{qt6dir}/plugins/egldeviceintegrations
%{qt6dir}/plugins/egldeviceintegrations/libqeglfs-emu-integration.so

%files -n Qt6Gui-platform-eglfs-devel
%defattr(644,root,root,755)
%{_includedir}/qt6/QtEglFSDeviceIntegration
%{_libdir}/libQt6EglFSDeviceIntegration.so
%{_libdir}/cmake/Qt6EglFSDeviceIntegrationPrivate
%{_libdir}/libQt6EglFSDeviceIntegration.prl
%{qt6dir}/mkspecs/modules/qt_lib_eglfsdeviceintegration_private.pri
%{qt6dir}/modules/EglFSDeviceIntegrationPrivate.json
%{qt6dir}/metatypes/qt6eglfsdeviceintegrationprivate_metatypes.json

%if %{with kms}
%files -n Qt6Gui-platform-eglfs-kms
%defattr(644,root,root,755)
%{_libdir}/libQt6EglFsKmsSupport.so.*.*.*
%ghost %{_libdir}/libQt6EglFsKmsSupport.so.6
%{_libdir}/libQt6EglFsKmsGbmSupport.so.*.*.*
%ghost %{_libdir}/libQt6EglFsKmsGbmSupport.so.6
%{qt6dir}/plugins/egldeviceintegrations/libqeglfs-kms-integration.so
%{qt6dir}/plugins/egldeviceintegrations/libqeglfs-kms-egldevice-integration.so

%files -n Qt6Gui-platform-eglfs-kms-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6EglFsKmsSupport.so
%{_libdir}/libQt6EglFsKmsGbmSupport.so
%{_includedir}/qt6/QtEglFsKmsGbmSupport
%{_includedir}/qt6/QtEglFsKmsSupport
%{_libdir}/libQt6EglFsKmsGbmSupport.prl
%{_libdir}/libQt6EglFsKmsSupport.prl
%{_libdir}/cmake/Qt6EglFsKmsGbmSupportPrivate
%{_libdir}/cmake/Qt6EglFsKmsSupportPrivate
%{_libdir}/cmake/Qt6Gui/Qt6QEglFSKmsEglDeviceIntegrationPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QEglFSKmsGbmIntegrationPlugin*.cmake
%{qt6dir}/mkspecs/modules/qt_lib_eglfs_kms_support_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_eglfs_kms_gbm_support_private.pri
%{qt6dir}/modules/EglFsKmsGbmSupportPrivate.json
%{qt6dir}/modules/EglFsKmsSupportPrivate.json
%{qt6dir}/metatypes/qt6eglfskmssupportprivate_metatypes.json
%{qt6dir}/metatypes/qt6eglfskmsgbmsupportprivate_metatypes.json
%endif

%files -n Qt6Gui-platform-eglfs-x11
%defattr(644,root,root,755)
%{qt6dir}/plugins/egldeviceintegrations/libqeglfs-x11-integration.so
%{_libdir}/cmake/Qt6Gui/Qt6QEglFSX11IntegrationPlugin*.cmake

%files -n Qt6Gui-platform-linuxfb
%defattr(644,root,root,755)
%{qt6dir}/plugins/platforms/libqlinuxfb.so
%{_libdir}/cmake/Qt6Gui/Qt6QLinuxFbIntegrationPlugin*.cmake

%files -n Qt6Gui-platform-vnc
%defattr(644,root,root,755)
%{qt6dir}/plugins/platforms/libqvnc.so

%files -n Qt6Gui-platform-vnc-devel
%defattr(644,root,root,755)
%{_libdir}/cmake/Qt6Gui/Qt6QVncIntegrationPlugin*.cmake

%files -n Qt6Gui-platform-xcb
%defattr(644,root,root,755)
%{_libdir}/libQt6XcbQpa.so.*.*.*
%ghost %{_libdir}/libQt6XcbQpa.so.6
%{qt6dir}/plugins/platforms/libqxcb.so
# loaded from src/plugins/platforms/xcb/gl_integrations/qxcbglintegrationfactory.cpp
%dir %{qt6dir}/plugins/xcbglintegrations
%{_libdir}/cmake/Qt6Gui/Qt6QXcbIntegrationPlugin*.cmake

%files -n Qt6Gui-platform-xcb-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6XcbQpa.so
%{_libdir}/libQt6XcbQpa.prl
%{_libdir}/cmake/Qt6XcbQpaPrivate
%{qt6dir}/mkspecs/modules/qt_lib_xcb_qpa_lib_private.pri
%{qt6dir}/modules/XcbQpaPrivate.json
%{qt6dir}/metatypes/qt6xcbqpaprivate_metatypes.json

%files -n Qt6Gui-platform-xcb-egl
%defattr(644,root,root,755)
%{qt6dir}/plugins/xcbglintegrations/libqxcb-egl-integration.so
%{_libdir}/cmake/Qt6Gui/Qt6QXcbEglIntegrationPlugin*.cmake

%if %{with opengl_desktop}
%files -n Qt6Gui-platform-xcb-glx
%defattr(644,root,root,755)
%{qt6dir}/plugins/xcbglintegrations/libqxcb-glx-integration.so
%{_libdir}/cmake/Qt6Gui/Qt6QXcbGlxIntegrationPlugin*.cmake
%endif

%if %{with gtk}
%files -n Qt6Gui-platformtheme-gtk3
%defattr(644,root,root,755)
%{qt6dir}/plugins/platformthemes/libqgtk3.so
%{_libdir}/cmake/Qt6Gui/Qt6QGtk3ThemePlugin*.cmake
%endif

%files -n Qt6Gui-platformtheme-xdgdesktopportal
%defattr(644,root,root,755)
%{qt6dir}/plugins/platformthemes/libqxdgdesktopportal.so
%{_libdir}/cmake/Qt6Gui/Qt6QXdgDesktopPortalThemePlugin*.cmake

%files -n Qt6Gui-devel
%defattr(644,root,root,755)
%attr(755,root,root) %{qt6dir}/libexec/qvkgen
%{_libdir}/libQt6Gui.so
%{_libdir}/libQt6Gui.prl
%{qt6dir}/metatypes/qt6gui_metatypes.json
%{_includedir}/qt6/QtGui
%{_pkgconfigdir}/Qt6Gui.pc
%{_libdir}/cmake/Qt6Gui/Qt6Gui*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QEvdevKeyboardPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QEvdevMousePlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QEvdevTabletPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QEvdevTouchScreenPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QGifPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QICOPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QJpegPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QComposePlatformInputContextPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QIbusPlatformInputContextPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QMinimalIntegrationPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QOffscreenIntegrationPlugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QICNSPlugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QJp2Plugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QMngPlugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QTgaPlugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QTiffPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QVkKhrDisplayIntegrationPlugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QWebpPlugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QWbmpPlugin*.cmake
%{_libdir}/cmake/Qt6GuiPrivate
%{_libdir}/cmake/Qt6GuiTools
%{qt6dir}/mkspecs/modules/qt_lib_gui.pri
%{qt6dir}/mkspecs/modules/qt_lib_gui_private.pri
%{qt6dir}/modules/Gui.json

%files -n Qt6InputSupport-devel
%defattr(644,root,root,755)
%{_includedir}/qt6/QtInputSupport
%{_libdir}/libQt6InputSupport.a
%{_libdir}/libQt6InputSupport.prl
%{_libdir}/cmake/Qt6InputSupportPrivate
%{qt6dir}/mkspecs/modules/qt_lib_input_support_private.pri
%{qt6dir}/modules/InputSupportPrivate.json
%{qt6dir}/metatypes/qt6inputsupportprivate_metatypes.json

%files -n Qt6KmsSupport-devel
%defattr(644,root,root,755)
%{_includedir}/qt6/QtKmsSupport
%{_libdir}/libQt6KmsSupport.a
%{_libdir}/libQt6KmsSupport.prl
%{_libdir}/cmake/Qt6KmsSupportPrivate
%{qt6dir}/mkspecs/modules/qt_lib_kms_support_private.pri
%{qt6dir}/modules/KmsSupportPrivate.json
%{qt6dir}/metatypes/qt6kmssupportprivate_metatypes.json

%files -n Qt6Network
%defattr(644,root,root,755)
%{_libdir}/libQt6Network.so.*.*.*
%ghost %{_libdir}/libQt6Network.so.6
%dir %{qt6dir}/plugins/networkinformation
%{qt6dir}/plugins/networkinformation/libqconnman.so
%{qt6dir}/plugins/networkinformation/libqglib.so
%{qt6dir}/plugins/networkinformation/libqnetworkmanager.so
%dir %{qt6dir}/plugins/tls
%{qt6dir}/plugins/tls/libqcertonlybackend.so
%{qt6dir}/plugins/tls/libqopensslbackend.so

%files -n Qt6Network-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6Network.so
%{_libdir}/libQt6Network.prl
%{_includedir}/qt6/QtNetwork
%{_pkgconfigdir}/Qt6Network.pc
%{_libdir}/cmake/Qt6Network
%{_libdir}/cmake/Qt6NetworkPrivate
%{qt6dir}/mkspecs/modules/qt_lib_network.pri
%{qt6dir}/mkspecs/modules/qt_lib_network_private.pri
%{qt6dir}/modules/Network.json
%{qt6dir}/metatypes/qt6network_metatypes.json

%files -n Qt6OpenGL
%defattr(644,root,root,755)
%{_libdir}/libQt6OpenGL.so.*.*.*
%ghost %{_libdir}/libQt6OpenGL.so.6
%{_libdir}/libQt6OpenGLWidgets.so.*.*.*
%ghost %{_libdir}/libQt6OpenGLWidgets.so.6

%files -n Qt6OpenGL-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6OpenGL.so
%{_libdir}/libQt6OpenGLWidgets.so
%{_libdir}/libQt6OpenGL.prl
%{_libdir}/libQt6OpenGLWidgets.prl
%{_includedir}/qt6/QtOpenGL
%{_includedir}/qt6/QtOpenGLWidgets
%{_pkgconfigdir}/Qt6OpenGL.pc
%{_pkgconfigdir}/Qt6OpenGLWidgets.pc
%{_libdir}/cmake/Qt6OpenGL
%{_libdir}/cmake/Qt6OpenGLPrivate
%{_libdir}/cmake/Qt6OpenGLWidgets
%{qt6dir}/mkspecs/modules/qt_lib_opengl.pri
%{qt6dir}/mkspecs/modules/qt_lib_opengl_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_openglwidgets.pri
%{qt6dir}/modules/OpenGL.json
%{qt6dir}/modules/OpenGLWidgets.json
%{qt6dir}/metatypes/qt6opengl_metatypes.json
%{qt6dir}/metatypes/qt6openglwidgets_metatypes.json

%files -n Qt6PrintSupport
%defattr(644,root,root,755)
%{_libdir}/libQt6PrintSupport.so.*.*.*
%ghost %{_libdir}/libQt6PrintSupport.so.6
# loaded from src/printsupport/kernel/qplatformprintplugin.cpp
%dir %{qt6dir}/plugins/printsupport
%if %{with cups}
%{qt6dir}/plugins/printsupport/libcupsprintersupport.so
%endif

%files -n Qt6PrintSupport-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6PrintSupport.so
%{_libdir}/libQt6PrintSupport.prl
%{_includedir}/qt6/QtPrintSupport
%{_pkgconfigdir}/Qt6PrintSupport.pc
%dir %{_libdir}/cmake/Qt6PrintSupport
%{_libdir}/cmake/Qt6PrintSupport/Qt6PrintSupport*.cmake
%if %{with cups}
%{_libdir}/cmake/Qt6PrintSupport/Qt6QCupsPrinterSupportPlugin*.cmake
%endif
%{_libdir}/cmake/Qt6PrintSupportPrivate
%{qt6dir}/mkspecs/modules/qt_lib_printsupport.pri
%{qt6dir}/mkspecs/modules/qt_lib_printsupport_private.pri
%{qt6dir}/modules/PrintSupport.json
%{qt6dir}/metatypes/qt6printsupport_metatypes.json

%files -n Qt6Sql
%defattr(644,root,root,755)
%{_libdir}/libQt6Sql.so.*.*.*
%ghost %{_libdir}/libQt6Sql.so.6
# loaded from src/sql/kernel/qsqldatabase.cpp
%dir %{qt6dir}/plugins/sqldrivers
# common for base -devel and plugin-specific files
%dir %{_libdir}/cmake/Qt6Sql

%if %{with ibmdb2}
%files -n Qt6Sql-sqldriver-db2
%defattr(644,root,root,755)
%{qt6dir}/plugins/sqldrivers/libqsqldb2.so
%{_libdir}/cmake/Qt6Sql/Qt6QDB2DriverPlugin*.cmake
%endif

%if %{with ibase}
%files -n Qt6Sql-sqldriver-ibase
%defattr(644,root,root,755)
%{qt6dir}/plugins/sqldrivers/libqsqlibase.so
%{_libdir}/cmake/Qt6Sql/Qt6QIBaseDriverPlugin*.cmake
%endif

%if %{with sqlite3}
%files -n Qt6Sql-sqldriver-sqlite3
%defattr(644,root,root,755)
%{qt6dir}/plugins/sqldrivers/libqsqlite.so
%{_libdir}/cmake/Qt6Sql/Qt6QSQLiteDriverPlugin*.cmake
%endif

%if %{with mysql}
%files -n Qt6Sql-sqldriver-mysql
%defattr(644,root,root,755)
%{qt6dir}/plugins/sqldrivers/libqsqlmysql.so
%{_libdir}/cmake/Qt6Sql/Qt6QMYSQLDriverPlugin*.cmake
%endif

%if %{with oci}
%files -n Qt6Sql-sqldriver-oci
%defattr(644,root,root,755)
%{qt6dir}/plugins/sqldrivers/libqsqloci.so
%{_libdir}/cmake/Qt6Sql/Qt6QOCIDriverPlugin*.cmake
%endif

%if %{with odbc}
%files -n Qt6Sql-sqldriver-odbc
%defattr(644,root,root,755)
%{qt6dir}/plugins/sqldrivers/libqsqlodbc.so
%{_libdir}/cmake/Qt6Sql/Qt6QODBCDriverPlugin*.cmake
%endif

%if %{with pgsql}
%files -n Qt6Sql-sqldriver-pgsql
%defattr(644,root,root,755)
%{qt6dir}/plugins/sqldrivers/libqsqlpsql.so
%{_libdir}/cmake/Qt6Sql/Qt6QPSQLDriverPlugin*.cmake
%endif

%files -n Qt6Sql-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6Sql.so
%{_libdir}/libQt6Sql.prl
%{_includedir}/qt6/QtSql
%{_pkgconfigdir}/Qt6Sql.pc
%{_libdir}/cmake/Qt6Sql/Qt6Sql*.cmake
%{_libdir}/cmake/Qt6SqlPrivate
%{qt6dir}/mkspecs/modules/qt_lib_sql.pri
%{qt6dir}/mkspecs/modules/qt_lib_sql_private.pri
%{qt6dir}/modules/Sql.json
%{qt6dir}/metatypes/qt6sql_metatypes.json

%files -n Qt6Test
%defattr(644,root,root,755)
%{_libdir}/libQt6Test.so.*.*.*
%ghost %{_libdir}/libQt6Test.so.6

%files -n Qt6Test-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6Test.so
%{_libdir}/libQt6Test.prl
%{_includedir}/qt6/QtTest
%{_pkgconfigdir}/Qt6Test.pc
%{_libdir}/cmake/Qt6BuildInternals/QtStandaloneTestTemplateProject
%{_libdir}/cmake/Qt6BuildInternals/StandaloneTests/QtBaseTestsConfig.cmake
%{_libdir}/cmake/Qt6Test
%{_libdir}/cmake/Qt6TestPrivate
%attr(755,root,root) %{qt6dir}/libexec/qt-internal-configure-tests
%{qt6dir}/metatypes/qt6test_metatypes.json
%{qt6dir}/mkspecs/modules/qt_lib_testlib.pri
%{qt6dir}/mkspecs/modules/qt_lib_testlib_private.pri
%{qt6dir}/modules/Test.json

%files -n Qt6WaylandClient
%defattr(644,root,root,755)
%{_libdir}/libQt6WaylandClient.so.*.*.*
%ghost %{_libdir}/libQt6WaylandClient.so.6
%attr(755,root,root) %{qt6dir}/libexec/qtwaylandscanner
%{qt6dir}/plugins/platforms/libqwayland.so
%dir %{qt6dir}/plugins/wayland-decoration-client
#%{qt6dir}/plugins/wayland-decoration-client/libadwaita.so
%{qt6dir}/plugins/wayland-decoration-client/libbradient.so
%dir %{qt6dir}/plugins/wayland-graphics-integration-client
%{qt6dir}/plugins/wayland-graphics-integration-client/libdmabuf-server.so
%{qt6dir}/plugins/wayland-graphics-integration-client/libdrm-egl-server.so
%{qt6dir}/plugins/wayland-graphics-integration-client/libqt-plugin-wayland-egl.so
%{qt6dir}/plugins/wayland-graphics-integration-client/libshm-emulation-server.so
%{qt6dir}/plugins/wayland-graphics-integration-client/libvulkan-server.so
%dir %{qt6dir}/plugins/wayland-shell-integration
%{qt6dir}/plugins/wayland-shell-integration/libfullscreen-shell-v1.so
#%{qt6dir}/plugins/wayland-shell-integration/libivi-shell.so
#%{qt6dir}/plugins/wayland-shell-integration/libqt-shell.so
%{qt6dir}/plugins/wayland-shell-integration/libwl-shell-plugin.so
%{qt6dir}/plugins/wayland-shell-integration/libxdg-shell.so

%files -n Qt6WaylandClient-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6WaylandClient.so
%{_libdir}/libQt6WaylandClient.prl
%{_includedir}/qt6/QtWaylandClient
%dir %{_datadir}/qt6/wayland
%{_datadir}/qt6/wayland/extensions
%{_datadir}/qt6/wayland/protocols
%{_pkgconfigdir}/Qt6WaylandClient.pc
%{_libdir}/cmake/Qt6Gui/Qt6DmaBufServerBufferPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6DrmEglServerBufferPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QWaylandIntegrationPlugin*.cmake
#%{_libdir}/cmake/Qt6Gui/Qt6QWaylandAdwaitaDecorationPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QWaylandBradientDecorationPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QWaylandEglClientBufferPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QWaylandFullScreenShellV1IntegrationPlugin*.cmake
%{_libdir}/cmake/Qt6WaylandClient
%{_libdir}/cmake/Qt6WaylandClientPrivate
%{_libdir}/cmake/Qt6WaylandScannerTools
%{qt6dir}/metatypes/qt6waylandclient_metatypes.json
%{qt6dir}/mkspecs/modules/qt_lib_waylandclient.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandclient_private.pri
%{qt6dir}/modules/WaylandClient.json

%files -n Qt6Widgets
%defattr(644,root,root,755)
%{_libdir}/libQt6Widgets.so.*.*.*
%ghost %{_libdir}/libQt6Widgets.so.6
%dir %{qt6dir}/plugins/styles

%files -n Qt6Widgets-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6Widgets.so
%{_libdir}/libQt6Widgets.prl
%{_includedir}/qt6/QtWidgets
%{_pkgconfigdir}/Qt6Widgets.pc
%{_libdir}/cmake/Qt6Widgets
%{_libdir}/cmake/Qt6WidgetsPrivate
%{_libdir}/cmake/Qt6WidgetsTools
%{qt6dir}/metatypes/qt6widgets_metatypes.json
%{qt6dir}/mkspecs/modules/qt_lib_widgets.pri
%{qt6dir}/mkspecs/modules/qt_lib_widgets_private.pri
%{qt6dir}/modules/Widgets.json

%files -n Qt6Xml
%defattr(644,root,root,755)
%{_libdir}/libQt6Xml.so.*.*.*
%ghost %{_libdir}/libQt6Xml.so.6

%files -n Qt6Xml-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6Xml.so
%{_libdir}/libQt6Xml.prl
%{_includedir}/qt6/QtXml
%{_pkgconfigdir}/Qt6Xml.pc
%{_libdir}/cmake/Qt6Xml
%{_libdir}/cmake/Qt6XmlPrivate
%{qt6dir}/metatypes/qt6xml_metatypes.json
%{qt6dir}/mkspecs/modules/qt_lib_xml.pri
%{qt6dir}/mkspecs/modules/qt_lib_xml_private.pri
%{qt6dir}/modules/Xml.json

%files -n qt6-doc-common
%defattr(644,root,root,755)
%dir %{_docdir}/qt6-doc
%{_docdir}/qt6-doc/config
%{_docdir}/qt6-doc/global

%if %{with doc}
%files doc
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtdoc
%{_docdir}/qt6-doc/qmake
%{_docdir}/qt6-doc/qtcmake
%{_docdir}/qt6-doc/qtconcurrent
%{_docdir}/qt6-doc/qtcore
%{_docdir}/qt6-doc/qtdbus
%{_docdir}/qt6-doc/qtgui
%{_docdir}/qt6-doc/qtimageformats
%{_docdir}/qt6-doc/qtnetwork
%{_docdir}/qt6-doc/qtopengl
%{_docdir}/qt6-doc/qtprintsupport
%{_docdir}/qt6-doc/qtsql
%{_docdir}/qt6-doc/qttestlib
%{_docdir}/qt6-doc/qtwidgets
%{_docdir}/qt6-doc/qtxml

%{_docdir}/qt6-doc/qtgraphs
%{_docdir}/qt6-doc/qtgrpc
%{_docdir}/qt6-doc/qthttpserver
%{_docdir}/qt6-doc/qtlocation
%{_docdir}/qt6-doc/qtprotobuf
%{_docdir}/qt6-doc/qtqmlcompiler
%{_docdir}/qt6-doc/qtqmlnetwork
%if %{with qtquick3dphysics}
%{_docdir}/qt6-doc/qtquick3dphysics
%endif
%{_docdir}/qt6-doc/qtquickeffectmaker
%{_docdir}/qt6-doc/qtspatialaudio
%{_docdir}/qt6-doc/qttexttospeech
%{_docdir}/qt6-doc/qtwaylandclient

%files doc-qch
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtdoc.qch
%{_docdir}/qt6-doc/qmake.qch
%{_docdir}/qt6-doc/qtcmake.qch
%{_docdir}/qt6-doc/qtconcurrent.qch
%{_docdir}/qt6-doc/qtcore.qch
%{_docdir}/qt6-doc/qtdbus.qch
%{_docdir}/qt6-doc/qtgui.qch
%{_docdir}/qt6-doc/qtimageformats.qch
%{_docdir}/qt6-doc/qtnetwork.qch
%{_docdir}/qt6-doc/qtopengl.qch
%{_docdir}/qt6-doc/qtprintsupport.qch
%{_docdir}/qt6-doc/qtsql.qch
%{_docdir}/qt6-doc/qttestlib.qch
%{_docdir}/qt6-doc/qtwidgets.qch
%{_docdir}/qt6-doc/qtxml.qch

%{_docdir}/qt6-doc/qtgraphs.qch
%{_docdir}/qt6-doc/qtgrpc.qch
%{_docdir}/qt6-doc/qthttpserver.qch
%{_docdir}/qt6-doc/qtlocation.qch
%{_docdir}/qt6-doc/qtprotobuf.qch
%{_docdir}/qt6-doc/qtqmlcompiler.qch
%{_docdir}/qt6-doc/qtqmlnetwork.qch
%if %{with qtquick3dphysics}
%{_docdir}/qt6-doc/qtquick3dphysics.qch
%endif
%{_docdir}/qt6-doc/qtquickeffectmaker.qch
%{_docdir}/qt6-doc/qtspatialaudio.qch
%{_docdir}/qt6-doc/qttexttospeech.qch
%{_docdir}/qt6-doc/qtwaylandclient.qch
%endif

%files examples
%defattr(644,root,root,755)
%{_examplesdir}/qt6

%files -n qt6-build
%defattr(644,root,root,755)
%{_bindir}/qt-cmake-qt6
%{_bindir}/moc-qt6
%{_bindir}/qdbuscpp2xml-qt6
%{_bindir}/qdbusxml2cpp-qt6
#%{_bindir}/qdoc-qt6
%{_bindir}/qlalr-qt6
%{_bindir}/qmake-qt6
%{_bindir}/rcc-qt6
%{_bindir}/uic-qt6
%attr(755,root,root) %{qt6dir}/bin/androiddeployqt6
%attr(755,root,root) %{qt6dir}/bin/qdbuscpp2xml
%attr(755,root,root) %{qt6dir}/bin/qdbusxml2cpp
%attr(755,root,root) %{qt6dir}/bin/qmake
%attr(755,root,root) %{qt6dir}/bin/qmake6
%attr(755,root,root) %{qt6dir}/bin/qt-cmake
%attr(755,root,root) %{qt6dir}/bin/qt-cmake-create
%attr(755,root,root) %{qt6dir}/bin/qt-configure-module
%attr(755,root,root) %{qt6dir}/libexec/moc
%attr(755,root,root) %{qt6dir}/libexec/qlalr
%attr(755,root,root) %{qt6dir}/libexec/rcc
%attr(755,root,root) %{qt6dir}/libexec/uic
%attr(755,root,root) %{qt6dir}/libexec/cmake_automoc_parser
%attr(755,root,root) %{qt6dir}/libexec/qt-cmake-private
%{qt6dir}/libexec/qt-cmake-private-install.cmake
%attr(755,root,root) %{qt6dir}/libexec/qt-cmake-standalone-test
%attr(755,root,root) %{qt6dir}/libexec/qt-internal-configure-examples
%attr(755,root,root) %{qt6dir}/libexec/qt_cyclonedx_generator.py
%attr(755,root,root) %{qt6dir}/libexec/syncqt
%attr(755,root,root) %{qt6dir}/libexec/tracepointgen
%{qt6dir}/mkspecs/*.pri
%{qt6dir}/mkspecs/aix-*
%{qt6dir}/mkspecs/android-*
%{qt6dir}/mkspecs/common
%{qt6dir}/mkspecs/cygwin-*
%{qt6dir}/mkspecs/darwin-*
%{qt6dir}/mkspecs/devices
%{qt6dir}/mkspecs/dummy
%{qt6dir}/mkspecs/features
%{qt6dir}/mkspecs/freebsd-*
%{qt6dir}/mkspecs/haiku-*
%{qt6dir}/mkspecs/hpuxi-*
%{qt6dir}/mkspecs/hurd-*
%{qt6dir}/mkspecs/integrity-armv7*
%{qt6dir}/mkspecs/integrity-armv8*
%{qt6dir}/mkspecs/integrity-x86
%{qt6dir}/mkspecs/linux-*
%{qt6dir}/mkspecs/lynxos-*
%{qt6dir}/mkspecs/macx-*
%{qt6dir}/mkspecs/netbsd-*
%{qt6dir}/mkspecs/openbsd-*
%{qt6dir}/mkspecs/qnx-*
%{qt6dir}/mkspecs/solaris-*
%{qt6dir}/mkspecs/unsupported
%{qt6dir}/mkspecs/vxworks-clang
%{qt6dir}/mkspecs/wasm-emscripten
%{qt6dir}/mkspecs/wasm-emscripten-64
%{qt6dir}/mkspecs/win32-*
