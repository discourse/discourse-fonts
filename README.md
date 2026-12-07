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

`src/InterVariable.woff2` is the full upstream font. It is not part of the gem:
Discourse serves Unicode subsets cut from it, so a page only downloads the
characters it uses. After replacing it with a new upstream release, regenerate
the subsets from the repository root with Python 3.13:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r script/requirements-inter.txt
.venv/bin/python script/subset-inter.py
```

The Google Fonts ranges are vendored in `script/inter-unicode.json` from
[`@fontsource-variable/inter@5.3.0`](https://unpkg.com/@fontsource-variable/inter@5.3.0/unicode.json)
under the [SIL Open Font License](vendor/assets/fonts/Inter-License.txt).
To update the ranges, copy `unicode.json` from the new package version and
update the link above. The script also adds files for arrows, symbols and
other characters outside those ranges, except combining marks and private-use
characters. Commit the subset files and `InterVariable-subsets.json` together.
