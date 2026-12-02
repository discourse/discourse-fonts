## Discourse Fonts

This gem is used to distribute all fonts used for the [Discourse forum software](https://discourse.org/). The main repository for Discourse is [https://github.com/discourse/discourse](https://github.com/discourse/discourse).

This gem can be found on RubyGems at [https://rubygems.org/gems/discourse-fonts](https://rubygems.org/gems/discourse-fonts).

### Adding fonts

Most fonts in this gem are from Google Fonts. When adding a new font, this is the process:

1. Download the font from Google Fonts
2. Make sure the license is added to a text file in vendor/assets/fonts. Sometimes the license will already be present, e.g. OFL is a common license.
3. Copy the downloaded .ttf files to vendor/assets/fonts
4. Add the font name, stack, and variants for e.g. different weights to lib/discourse_fonts.rb following the existing examples
5. Bump the VERSION in this file

To test this gem out locally, you can change the discourse/discourse gemfile to point to your local copy of this gem using the `path` option:

```
gem 'discourse-fonts', path: '/path/to/discourse-fonts'
```

Discourse symlinks the fonts in vendor/assets/fonts to the public/fonts directory, and it should update this symlink when you install the gem from the local path.

### Updating Inter

Replace `vendor/assets/fonts/InterVariable.woff2` with the upstream font and keep
its OFL notice alongside it. From the repository root, regenerate the web fonts
with Python 3.13 and the pinned build dependencies:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r script/requirements-inter.txt
.venv/bin/python script/subset-inter.py
```

The generator assigns characters using seven [Google Fonts subset definitions](https://github.com/googlefonts/nam-files).
The Latin file also includes the Unicode Arrows block for navigation text.
An eighth file covers the remaining characters in the source font. FontTools
builds the WOFF2 files and checks character coverage and the variation axes.
The generated CSS ranges advertise only characters assigned to each file.

Commit the rebuilt files in `vendor/assets/fonts/` and their generated `InterVariable-subsets.json` manifest
together. The gem ships these artifacts and the original font. Python is needed
only when regenerating them.
