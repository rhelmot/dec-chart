{
    nix-gitignore,
    stdenvNoCC,
    python3,
    mermaid-cli,
}:
let
  src = nix-gitignore.gitignoreSource ["*.nix\n"] ./.;
in stdenvNoCC.mkDerivation {
    name = "decchart-site";
    inherit src;
    nativeBuildInputs = [
        (python3.withPackages (p: with p; [ pyyaml ]))
        mermaid-cli
    ];

    env = {
        XDG_CONFIG_HOME = "/tmp/.chromium/config";
        XDG_CACHE_HOME = "/tmp/.chromium/cache";
    };
}
