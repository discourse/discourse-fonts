# frozen_string_literal: true

module DiscourseFonts
  VERSION = "0.0.20"

  # Last matching face wins in CSS. The first face covers symbols and remaining scripts.
  INTER_SUBSETS = {
    "Extended" => "U+0E00-0EFF,U+1D00-1DFF,U+2000-27FF,U+2900-2BFF,U+2E00-2EFF,U+A900-A9FF," \
                  "U+E000-E2FF,U+EE00-EEFF,U+F600-F6FF,U+1F100-1F1FF,U+1F800-1F8FF",
    "Cyrillic" => "U+0400-052F,U+1C80-1C8F,U+2DE0-2DFF,U+A640-A69F",
    "Greek" => "U+0370-03FF,U+1F00-1FFF",
    "LatinExt" => "U+0100-02FF,U+1D00-1DBF,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF",
    "Latin" => "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC," \
               "U+0300-036F,U+2000-206F,U+20AC,U+2122,U+2190-2199,U+2212,U+2215,U+FEFF,U+FFFD"
  }.freeze

  def self.path_for_fonts
    File.expand_path("../../vendor/assets/fonts", __FILE__)
  end

  def self.fonts
    @fonts ||=
      [
        { name: "Arial", stack: "Arial, sans-serif" },
        { name: "System", stack: "system-ui, Arial, sans-serif" },
        {
          name: "Open Sans",
          stack: "Open Sans, Arial, sans-serif",
          variants: [
            {
              filename: "OpenSans-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            { filename: "OpenSans-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Oxanium",
          stack: "Oxanium, Arial, sans-serif",
          variants: [
            { filename: "oxanium-regular.woff2", format: "woff2", weight: 400 },
            { filename: "oxanium-bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Roboto",
          stack: "Roboto, Arial, sans-serif",
          variants: [
            { filename: "Roboto-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Roboto-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Lato",
          stack: "Lato, Arial, sans-serif",
          variants: [
            { filename: "Lato-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Lato-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Inter",
          stack: "Inter, Arial, sans-serif",
          font_feature_settings: "'calt' 0",
          # calt is enabled by default, but we need to disable it so it does no conflict with markdown typographer which
          # performs similar oprations.
          subset_variants: INTER_SUBSETS.map do |name, range|
            { filename: "InterVariable-#{name}.woff2", format: "woff2",
              weight: "100 900", unicode_range: range }
          end,
          # Inter is variable font, so the same file is used for all weights.
          variants: [
            {
              filename: "InterVariable.woff2",
              format: "woff2",
              weight: "100 900"
            }
          ]
        },
        {
          name: "NotoSansJP",
          stack: "NotoSansJP, Arial, sans-serif",
          variants: [
            {
              filename: "NotoSansJP-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            { filename: "NotoSansJP-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Montserrat",
          stack: "Montserrat, Arial, sans-serif",
          variants: [
            {
              filename: "Montserrat-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            { filename: "Montserrat-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "RobotoCondensed",
          stack: "RobotoCondensed, Arial, sans-serif",
          variants: [
            {
              filename: "RobotoCondensed-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            {
              filename: "RobotoCondensed-Bold.woff2",
              format: "woff2",
              weight: 700
            }
          ]
        },
        {
          name: "SourceSansPro",
          stack: "SourceSansPro, Arial, sans-serif",
          variants: [
            {
              filename: "SourceSansPro-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            {
              filename: "SourceSansPro-Bold.woff2",
              format: "woff2",
              weight: 700
            }
          ]
        },
        {
          name: "Oswald",
          stack: "Oswald, Arial, sans-serif",
          variants: [
            { filename: "Oswald-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Oswald-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Raleway",
          stack: "Raleway, Arial, sans-serif",
          variants: [
            { filename: "Raleway-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Raleway-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "RobotoMono",
          stack: "RobotoMono, Arial, sans-serif",
          variants: [
            {
              filename: "RobotoMono-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            { filename: "RobotoMono-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Poppins",
          stack: "Poppins, Arial, sans-serif",
          variants: [
            { filename: "Poppins-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Poppins-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "NotoSans",
          stack: "NotoSans, Arial, sans-serif",
          variants: [
            {
              filename: "NotoSans-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            { filename: "NotoSans-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "RobotoSlab",
          stack: "RobotoSlab, Arial, sans-serif",
          variants: [
            {
              filename: "RobotoSlab-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            { filename: "RobotoSlab-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Merriweather",
          stack: "Merriweather, Arial, sans-serif",
          variants: [
            {
              filename: "Merriweather-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            {
              filename: "Merriweather-Bold.woff2",
              format: "woff2",
              weight: 700
            }
          ]
        },
        {
          name: "Ubuntu",
          stack: "Ubuntu, Arial, sans-serif",
          variants: [
            { filename: "Ubuntu-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Ubuntu-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "PTSans",
          stack: "PTSans, Arial, sans-serif",
          variants: [
            { filename: "PTSans-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "PTSans-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "PlayfairDisplay",
          stack: "PlayfairDisplay, Arial, sans-serif",
          variants: [
            {
              filename: "PlayfairDisplay-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            {
              filename: "PlayfairDisplay-Bold.woff2",
              format: "woff2",
              weight: 700
            }
          ]
        },
        {
          name: "Nunito",
          stack: "Nunito, Arial, sans-serif",
          variants: [
            { filename: "Nunito-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Nunito-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Lora",
          stack: "Lora, Arial, sans-serif",
          variants: [
            { filename: "Lora-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Lora-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        {
          name: "Mukta",
          stack: "Mukta, Arial, sans-serif",
          variants: [
            { filename: "Mukta-Regular.woff2", format: "woff2", weight: 400 },
            { filename: "Mukta-Bold.woff2", format: "woff2", weight: 700 }
          ]
        },
        { name: "Helvetica", stack: "Helvetica, Arial, sans-serif" },
        {
          name: "JetBrains Mono",
          stack: "JetBrains Mono, Consolas, Monaco, monospace",
          monospace: true,
          # ligatures can conflict with markdown typographer
          font_variant_ligatures: "none",
          variants: [
            {
              filename: "JetBrainsMono-Regular.woff2",
              format: "woff2",
              weight: 400
            },
            {
              filename: "JetBrainsMono-Bold.woff2",
              format: "woff2",
              weight: 700
            }
          ]
        }
      ].map do |font|
        font[:key] = font[:name].underscore.tr(" ", "_")
        font
      end
  end
end
