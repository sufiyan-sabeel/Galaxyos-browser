#!/usr/bin/env python3
"""GalaxyOS Browser — a branded product of the BrowserOS build system.

This product does not fork the Chromium patches. It rides the same patch
set, the same Chromium version and the same bundled agent server as
BrowserOS, and changes identity: names, bundle ids, installer GUIDs,
artifact filenames, desktop integration and the Chromium branding overlay.

That is deliberate. A patch fork of Chromium 155 is unmaintainable for a
single developer; a product profile is a supported extension point of the
upstream build system (bos_build/products/__init__.py documents it), so
upstream security fixes keep landing by rebasing this repository.
"""

from pathlib import Path

from ...core.products import (
    BROWSEROS_AGENT_EXTENSION_ID,
    BROWSEROS_BUG_REPORTER_EXTENSION_ID,
    LinuxProductIdentity,
    MacProductIdentity,
    ProductDescriptor,
    WindowsProductIdentity,
)

_INSTALLER_GUID = "{D6D6AC36-1D2C-4455-A982-E14EF413D10C}"

# GalaxyOS ships the same agent server binary, installed at the same
# in-tree path the patched Chromium code resolves at runtime, so it
# shares BrowserOS's bundle instead of duplicating it. Duplicating
# would produce two bundles owning one output path, which the
# packaging and signing steps walk as a list.
SHARED_SERVER_BUNDLE_ID = "browseros-server"


def _replacements() -> tuple[tuple[str, str], ...]:
    """Chromium string-table replacements.

    Same shape as ProductDescriptor._replacements(), but the token is the
    short name "GalaxyOS" rather than the full "GalaxyOS Browser": Chromium
    strings are laid out for a one-word brand, and substituting a two-word
    name overflows fixed-width UI (menus, about box, error pages).
    """
    return (
        (
            r"The Chromium Authors. All rights reserved.",
            "The GalaxyOS Browser Authors. All rights reserved.",
        ),
        (
            r"Google LLC. All rights reserved.",
            "The GalaxyOS Browser Authors. All rights reserved.",
        ),
        (r"The Chromium Authors", "GalaxyOS Browser Software"),
        (r"Google Chrome", "GalaxyOS Browser"),
        (r"(Google)(?! Play)", "GalaxyOS"),
        (r"Chromium", "GalaxyOS"),
        (r"Chrome", "GalaxyOS"),
    )


GALAXYOS_PRODUCT = ProductDescriptor.define(
    id="galaxyos",
    display_name="GalaxyOS Browser",
    windows_installer_guid=_INSTALLER_GUID,
    summary="An anime-inspired, privacy-conscious, AI-powered cross-platform browser",
    description=(
        "GalaxyOS Browser is a privacy-conscious web browser built on Chromium, "
        "with an integrated AI assistant and an agent automation layer."
    ),
    homepage_url="https://github.com/sufiyan-sabeel/Galaxyos-browser",
    support_url="https://github.com/sufiyan-sabeel/Galaxyos-browser/blob/main/docs/BUILD_GUIDE.md",
    bugtracker_url="https://github.com/sufiyan-sabeel/Galaxyos-browser/issues",
    required_extensions=(
        (BROWSEROS_AGENT_EXTENSION_ID, "GalaxyOS agent"),
        (BROWSEROS_BUG_REPORTER_EXTENSION_ID, "GalaxyOS bug reporter"),
    ),
    # Chrome extension ids are derived from the signing key, not the name, so
    # the upstream extension ids are reused unchanged. See docs/BRANDING_GUIDE.
    string_replacements=_replacements(),
    artifact_prefix="GalaxyOS-Browser",
    release_prefix="galaxyos",
    company_full_name="GalaxyOS",
    company_short_name="GalaxyOS",
    app_base_name="GalaxyOSBrowser",
    installer_full_name="GalaxyOS Browser Installer",
    dev_installer_full_name="GalaxyOS Browser Dev Installer",
    server_bundle_ids=(SHARED_SERVER_BUNDLE_ID,),
    mac=MacProductIdentity(
        bundle_id="com.galaxyos.GalaxyOSBrowser",
        dev_bundle_id="com.galaxyos.dev.GalaxyOSBrowser",
        signing_identifier="com.galaxyos.GalaxyOSBrowser",
        dev_signing_identifier="com.galaxyos.dev.GalaxyOSBrowser",
        framework_name="GalaxyOS Browser Framework.framework",
        dev_framework_name="GalaxyOS Browser Dev Framework.framework",
        dmg_volume_name="GalaxyOS Browser",
    ),
    linux=LinuxProductIdentity(
        package_name="galaxyos-browser",
        launcher_name="galaxyos-browser",
        desktop_id="galaxyos-browser.desktop",
        icon_name="galaxyos-browser",
        lib_dir="/usr/lib/galaxyos-browser",
        appimage_dir="/opt/galaxyos-browser",
        apparmor_profile_name="galaxyos-browser",
        metainfo_id="galaxyos-browser.desktop",
    ),
    windows=WindowsProductIdentity(
        app_user_model_id="GalaxyOS.GalaxyOSBrowser",
        installer_app_id=_INSTALLER_GUID,
    ),
)
