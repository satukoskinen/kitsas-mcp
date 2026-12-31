{
  description = "Kitsas-MCP CLI development environment";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  # Newer nixpkgs releases no longer provide Intel macOS packages.
  inputs.intelMac.url = "github:NixOS/nixpkgs/nixpkgs-26.05-darwin";

  outputs = { nixpkgs, intelMac, ... }:
    let
      systems = [ "aarch64-darwin" "x86_64-darwin" "aarch64-linux" "x86_64-linux" ];
    in {
      devShells = nixpkgs.lib.genAttrs systems (system:
        let
          source = if system == "x86_64-darwin" then intelMac else nixpkgs;
          pkgs = source.legacyPackages.${system};
          shell = extraTools: pkgs.mkShell {
            nativeBuildInputs = [ pkgs.qt6.qmake pkgs.python3 ] ++ extraTools;
            buildInputs = [ pkgs.qt6.qtbase ]
              ++ pkgs.lib.optional pkgs.stdenv.hostPlatform.isDarwin pkgs.apple-sdk_15;
          };
        in {
          default = shell [ ];
          desktop-tests = shell [ pkgs.docker-client pkgs.git pkgs.gnutar ];
        });
    };
}
