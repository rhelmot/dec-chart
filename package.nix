{
  fetchurl,
  nix-gitignore,
  stdenvNoCC,
  python3,
  mermaid-cli,
  jsonschema,
}:
let
  panzoom = fetchurl {
    url = "https://unpkg.com/panzoom@9.4.4/dist/panzoom.min.js";
    hash = "sha256-Ll0BSkYrt8eixUnbm+CTjK0eZxUeSQNgJ9/Ql8rytZs=";
  };
  src = nix-gitignore.gitignoreSource ["*.nix\n"] ./.;
  puppeteerConfig = builtins.toFile "puppeteer.json" (builtins.toJSON {
    args = [ "--no-sandbox" ];
  });
in stdenvNoCC.mkDerivation {
    name = "decchart-site";
    inherit src;
    nativeBuildInputs = [
        (python3.withPackages (p: with p; [ pyyaml ]))
        mermaid-cli
        jsonschema
    ];

    makeFlags = [ "MERMAID_ARGS=--puppeteerConfigFile=${puppeteerConfig}" ];

    preBuild = ''
      cp ${panzoom} static/panzoom.min.js
    '';

    env = {
        XDG_CONFIG_HOME = "/tmp/.chromium/config";
        XDG_CACHE_HOME = "/tmp/.chromium/cache";
    };
}
