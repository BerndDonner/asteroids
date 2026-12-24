{
  description = "Asteroids - Python and Pygame development environment";

  inputs = {
    nixos-config.url = "github:BerndDonner/NixOS-Config";
    nixpkgs.follows = "nixos-config/nixpkgs";
  };

  outputs =
    {
      self,
      nixpkgs,
      nixos-config,
      ...
    }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };

      pythonPackages = ps: [ ps.pygame-ce ];
      python = pkgs.python3.withPackages pythonPackages;
      game = pkgs.writeShellScriptBin "asteroids" ''
        exec ${python}/bin/python "${self}/main.py" "$@"
      '';
    in
    {
      packages.${system}.default = game;

      apps.${system} = {
        default = {
          type = "app";
          program = "${game}/bin/asteroids";
        };

        smoke-test = nixos-config.lib.mkSmokeTest {
          inherit pkgs;
          command = [
            "bash"
            "-ec"
            ''
              test -x "${game}/bin/asteroids"
              ${pkgs.coreutils}/bin/timeout 15s python -m unittest discover -s tests -v
            ''
          ];
        };
      };

      devShells.${system}.default = nixos-config.lib.mkPythonDevShell {
        inherit pkgs pythonPackages;
        inputs = { inherit nixos-config nixpkgs; };
        checkInputs = [ "nixos-config" ];
        flakeLockPath = ./flake.lock;
        symbol = "🐍";
        pythonVersion = pkgs.python3;
        message = "🐍 Pygame development shell ready";
      };
    };
}
