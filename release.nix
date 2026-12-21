{
  nixpkgs ? fetchTarball {
    url = "https://github.com/NixOS/nixpkgs/archive/60de194ac424df6c3e05d66179667dc3e57ce838.tar.gz";
    sha256 = "sha256-HDYiFubeq0jfEPJ3is3NP3YGHf+rMSREwNAyD/3PXIk=";
  },
}:
  let pkgs = import nixpkgs {};
in {
  site = pkgs.callPackage ./package.nix {};
}
