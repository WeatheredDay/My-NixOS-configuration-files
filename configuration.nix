
{ config, pkgs, pkgs-unstable, ... }:

{
  imports =
    [ # Include the results of the hardware scan.
      ./hardware-configuration.nix
    ];

nix.settings.experimental-features = [ "nix-command" "flakes" ];

  # Use the systemd-boot EFI boot loader.
  boot.loader.systemd-boot.enable = true;
  boot.loader.efi.canTouchEfiVariables = true;

  networking.hostName = "nixos"; # Define your hostname.
  # networking.wireless.enable = true;  # Enables wireless support via wpa_supplicant.

  # Configure network proxy if necessary
  # networking.proxy.default = "http://user:password@proxy:port/";
  # networking.proxy.noProxy = "127.0.0.1,localhost,internal.domain";

  # Enable networking
  networking.networkmanager.enable = true;

  # Set your time zone.
  time.timeZone = "America/Mexico_City";

  # Select internationalisation properties.
  i18n.defaultLocale = "en_US.UTF-8";

  # Enable the GNOME Desktop Environment.
  services.displayManager.gdm.enable = true;
  services.desktopManager.gnome.enable = true;

  # Configure keymap in X11
  services.xserver.xkb = {
    layout = "us";
    variant = "";
  };

  # Enable CUPS to print documents.
  services.printing.enable = true;

  # Enable sound with pipewire.
  services.pulseaudio.enable = false;
  security.rtkit.enable = true;
  services.pipewire = {
    enable = true;
    alsa.enable = true;
    alsa.support32Bit = true;
    pulse.enable = true;
    # If you want to use JACK applications, uncomment this
    # jack.enable = true;
  };


  # Define a user account. Don't forget to set a password with ‘passwd’.
  users.users."weatherdday" = {
    isNormalUser = true;
    description = "weatherdday";
    extraGroups = [ "networkmanager" "wheel" ];
    packages = with pkgs; [
    ];
  };

services.xserver.windowManager.qtile = {
  enable = true;
  extraPackages = python3Packages: with python3Packages; [
    qtile-extras
  ];
};

programs.steam = {
  enable = true;
  extraPackages = [ pkgs.adwaita-icon-theme ];
};

  # Allow unfree packages
  nixpkgs.config.allowUnfree = true;

  # List packages installed in system profile.
   environment.systemPackages = with pkgs; [
     vim 
     wget
#Nvim plugins
gnutar
curl
git
ripgrep
tree-sitter
gcc
#NvimLsp
pyright
nixd
nixfmt
#Normal programs
tmux
wine
tor-browser
kitty
pkgs-unstable.brave-origin
blender
qemu
virt-manager
obs-studio
discord
lua
pkgs.kdePackages.kdenlive
audacity
openlinkhub
pkgs-unstable.heroic
cisco-packet-tracer_9
rofi
neovim
kdePackages.dolphin
lxtask
#Screenshot software
  grim          # takes the screenshot
  slurp         # lets you select an area
  wl-clipboard  # copies it to the clipboard
#For setting resolution and fps on qtile wayland
wlr-randr
#Cybersecurity
nmap
nuclei
wireshark
#Python packages with added libraries or whatever
(pkgs.python3.withPackages (ps: with ps; [numpy pandas matplotlib tkinter polars qtile])) 
];
#nerdfont for neovim and kitty
fonts.packages = [
pkgs.nerd-fonts.jetbrains-mono
];


  systemd.services.openlinkhub = {
  description = "OpenLinkHub";
  wantedBy = [ "multi-user.target" ];
  preStart = ''
    for d in database static web; do
      [ -e "$d" ] || cp -r --no-preserve=mode ${pkgs.openlinkhub}/opt/OpenLinkHub/$d .
    done
  '';
  serviceConfig = {
    StateDirectory = "openlinkhub";
    WorkingDirectory = "/var/lib/openlinkhub";
    ExecStart = "${pkgs.openlinkhub}/opt/OpenLinkHub/OpenLinkHub";
    Restart = "on-failure";
  };
};


#Enable 32bit
hardware.graphics.enable32Bit = true;


  virtualisation.libvirtd.enable = true;
  programs.virt-manager.enable = true;



  # Start the default libvirt network automatically
  systemd.services.libvirt-default-network = {
    description = "Autostart libvirt default network";
    after = [ "libvirtd.service" ];
    requires = [ "libvirtd.service" ];
    wantedBy = [ "multi-user.target" ];
    serviceConfig = {
      Type = "oneshot";
      RemainAfterExit = true;
    };
    script = ''
      ${pkgs.libvirt}/bin/virsh -c qemu:///system net-autostart default || true
      ${pkgs.libvirt}/bin/virsh -c qemu:///system net-start default || true
    '';
  };






  # Some programs need SUID wrappers, can be configured further or are started in user sessions.
  #programs.mtr.enable = true;
  #programs.gnupg.agent = {
  #  enable = true;
  #  enableSSHSupport = true;
  #};

  # List services that you want to enable:

  #Enable the OpenSSH daemon.
  #services.openssh.enable = true;

  system.stateVersion = "26.05";

nix.gc = {
automatic = true;
dates = "weekly";
options = "--delete-older-than-30d";
};

}
