require "ipaddr"
require "yaml"

module DeployTarget
  FILE = File.expand_path("../.kamal/target.yml", __dir__)
  LABEL = /[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?/
  DNS = /\A(?:#{LABEL}\.)+[a-z]{2,63}\z/

  def self.load
    abort "No target. Run bin/configure first." unless File.file?(FILE)
    validate(YAML.safe_load_file(FILE))
  end

  def self.validate(values)
    abort "Expected a mapping in .kamal/target.yml." unless values.is_a?(Hash)
    target = { "arch" => "amd64", "user" => "ubuntu" }.merge(values)
    service, host, domain, arch, user = target.values_at("service", "host", "domain", "arch", "user")
    unless service.is_a?(String) && service.match?(/\A[a-z][a-z0-9]*(?:-[a-z0-9]+)*\z/) && service.size <= 63
      abort "Use a lowercase service name starting with a letter, up to 63 characters. Digits and internal hyphens are allowed."
    end
    unless host.is_a?(String) && ssh_host?(host)
      abort "Use an IPv4 address or DNS hostname for SSH. Set the user separately."
    end
    unless domain.is_a?(String) && domain.size <= 253 && domain.match?(DNS) &&
           !domain.match?(/(?:\A|\.)example\.(?:com|net|org)\z|\.(?:invalid|test|example|localhost)\z/)
      abort "Use a public DNS name without a scheme, port or path. Example domains are reserved."
    end
    abort "Choose amd64 or arm64." unless %w[amd64 arm64].include?(arch)
    abort "Invalid SSH user." unless user.is_a?(String) && user.match?(/\A[a-z_][a-z0-9_-]*\z/)
    target
  end

  def self.ssh_host?(host)
    return true if host.bytesize <= 253 && host.match?(DNS)
    host.match?(/\A\d{1,3}(?:\.\d{1,3}){3}\z/) && IPAddr.new(host).ipv4?
  rescue IPAddr::InvalidAddressError
    false
  end
end
