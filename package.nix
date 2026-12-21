{
    nix-gitignore,
    stdenvNoCC,
    python3,
    nodejs,
    importNpmLock,
}:
let
  src = nix-gitignore.gitignoreSource ["*.nix\n"] ./.;
in stdenvNoCC.mkDerivation {
    name = "decchart-site";
    inherit src;
    nativeBuildInputs = [
        importNpmLock.hooks.linkNodeModulesHook
        (python3.withPackages (p: with p; [ pyyaml ]))
    ];
    npmDeps = importNpmLock.buildNodeModules {
      npmRoot = src;
      inherit nodejs;
    };
}
