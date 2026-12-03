# frozen_string_literal: true

# Vendors Inter's Google Fonts subsets from Fontsource.
# Usage: ruby script/update-inter.rb VERSION

require "digest"
require "json"
require "net/http"
require "rubygems/package"
require "stringio"
require "zlib"

package = "@fontsource-variable/inter"
download =
  lambda do |url|
    response = Net::HTTP.get_response(URI(url))
    abort "GET #{url} failed with #{response.code}" if !response.is_a?(Net::HTTPSuccess)
    response.body
  end

version = ARGV.fetch(0) { abort "Usage: ruby script/update-inter.rb VERSION" }
fonts = File.expand_path("../vendor/assets/fonts", __dir__)

dist = JSON.parse(download.("https://registry.npmjs.org/#{package}/#{version}")).fetch("dist")
tarball = download.(dist.fetch("tarball"))
if dist.fetch("integrity") != "sha512-#{Digest::SHA512.base64digest(tarball)}"
  abort "#{package}@#{version} does not match its registry checksum"
end

files = {}
Gem::Package::TarReader.new(Zlib::GzipReader.new(StringIO.new(tarball))) do |tar|
  tar.each { |entry| files[entry.full_name] = entry.read if entry.file? }
end

ranges = JSON.parse(files.fetch("package/unicode.json"))
ranges.each_key do |subset|
  File.binwrite(
    File.join(fonts, "InterVariable-#{subset}.woff2"),
    files.fetch("package/files/inter-#{subset}-standard-normal.woff2"),
  )
end

manifest = { "source" => "#{package}@#{version}", "subsets" => ranges }
File.write(File.join(fonts, "InterVariable-subsets.json"), "#{JSON.pretty_generate(manifest)}\n")
