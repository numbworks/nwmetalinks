'''
A CLI application built on the top of nwmetalinks.
'''

# GLOBAL MODULES
import os
import subprocess
from argparse import ArgumentParser, Namespace
from shutil import get_terminal_size
from subprocess import CompletedProcess
from typing import Callable, Final, Optional

# LOCAL MODULES
from nwmetalinks import MetaLinkFactory, Validator
from setupinfo import CLI_DESCRIPTION, PROJECT_VERSION

# CONSTANTS
class CLISTRING:

    '''Collects all the CLI-related strings.'''

    OPTION_PACKAGENAME_FLAGS : Final[list[str]] = ["--package_name"]
    OPTION_PACKAGENAME_DEST : Final[str] = "package_name"
    OPTION_PACKAGENAME_REQUIRED : Final[bool] = True
    OPTION_PACKAGENAME_HELP : Final[str] = "The name of the package/identity for the metalink."

    OPTION_URLS_FLAGS : Final[list[str]] = ["--file_url"]
    OPTION_URLS_DEST : Final[str] = "file_url"
    OPTION_URLS_REQUIRED : Final[bool] = True
    OPTION_URLS_HELP : Final[str] = "One or multiple download URLs to include in the metalink file."
    OPTION_URLS_ACTION : Final[str] = "append"

    OPTION_FILENAMES_FLAGS : Final[list[str]] = ["--file_name"]
    OPTION_FILENAMES_DEST : Final[str] = "file_name"
    OPTION_FILENAMES_REQUIRED : Final[bool] = True
    OPTION_FILENAMES_HELP : Final[str] = "One or multiple filenames corresponding to the download URLs."
    OPTION_FILENAMES_ACTION : Final[str] = "append"

# STATIC CLASSES
class _MessageCollectionAsciiBannerManager():

    '''Collects all the messages used for logging and for the exceptions.'''

    @staticmethod
    def provided_version_empty_whitespace() -> str:
        return "The provided 'version' is empty or whitespace."

# CLASSES
class AsciiBannerManager:

    """
        Creates the ASCII banner for the provided library's version.
    """

    def __validate(self, version : str) -> None:

        """Validates the provided 'version'."""

        if not version or not version.strip():
            raise ValueError(_MessageCollectionAsciiBannerManager.provided_version_empty_whitespace())
    def __create_figlet(self) -> tuple:

        """Returns a tuple containing the figlet and its width."""

        lines : list[str] = [
            "'##::: ##:'##:::::'##:'##::::'##:'##::::::",
            " ###:: ##: ##:'##: ##: ###::'###: ##::::::",
            " ####: ##: ##: ##: ##: ####'####: ##::::::",
            " ## ## ##: ##: ##: ##: ## ### ##: ##::::::",
            " ##. ####: ##: ##: ##: ##. #: ##: ##::::::",
            " ##:. ###: ##: ##: ##: ##:... ##: ##::::::",
            " ##::. ##:. ###. ###:: ##:::: ##: ########",
            "..::::..:::...::...:::..:::::..::........:"
        ]

        return (os.linesep.join(lines), len(lines[0]))
    def __create_frame(self, version : str, max_length : int) -> tuple:

        """Returns a tuple containing the frame of the figlet."""

        version_token : str = f"Version: {version}"

        margin_length : int = 5
        total_length : int = max_length - len(version_token) - margin_length

        top_line : str = "*" * max_length
        bottom_line : str = f"{top_line[:total_length]}{version_token}{'*' * margin_length}"

        return (top_line, bottom_line)

    def create_standard(self, version : str) -> str:

        """Creates the standard ASCII banner."""

        self.__validate(version)

        figlet, max_length = self.__create_figlet()
        top_line, bottom_line = self.__create_frame(version, max_length)

        ascii_banner : str = os.linesep.join([
            top_line,
            figlet,
            bottom_line,
            ""
        ])

        return ascii_banner
    def create_mini(self, version : str) -> str:

        """
            Creates the mini ASCII banner:

                ***************
                * NWML v1.0.0 *
                ***************
        """

        self.__validate(version)

        assembly_name : str = "NWML"
        middle_line : str = f"* {assembly_name} v{version} *"

        top_line : str = "*" * len(middle_line)
        bottom_line : str = top_line

        ascii_banner : str = os.linesep.join([
            top_line,
            middle_line,
            bottom_line,
            ""
        ])

        return ascii_banner
    def create(self, version : str, terminal_width : int) -> str:

        """Creates either a standard or mini ASCII banner depending on the terminal width."""

        _, max_length = self.__create_figlet()

        if max_length <= terminal_width:
            return self.create_standard(version)
        else:
            return self.create_mini(version)
class TerminalWindowManager:

    '''Handles terminal window size.'''

    __shutil_width_function : Callable[[], Optional[int]]
    __stty_width_function : Callable[[], Optional[int]]

    cutoff_width : Final[int] = 70

    @staticmethod
    def default_shutil_width_function() -> Optional[int]:

        """Get terminal width using shutil (multi-platform)."""

        try:
            terminal_width : int = get_terminal_size().columns
            return terminal_width
        except:
            return None

    @staticmethod
    def default_stty_width_function() -> Optional[int]:

        """Get terminal width using stty command (Linux)."""

        try:
            process : CompletedProcess[str] = subprocess.run(
                ["/bin/sh", "-c", "stty size | cut -d' ' -f2"],
                capture_output = True,
                text = True,
                check = False
            )

            stty_output : str = process.stdout.strip()
            terminal_width : int = int(stty_output)

            if terminal_width >= 0:
                return terminal_width

            return None
        except:
            return None

    def __init__(
        self,
        shutil_width_function : Optional[Callable[[], Optional[int]]] = None,
        stty_width_function : Optional[Callable[[], Optional[int]]] = None
    ) -> None:

        if shutil_width_function is None:
            shutil_width_function = self.default_shutil_width_function

        if stty_width_function is None:
            stty_width_function = self.default_stty_width_function

        self.__shutil_width_function = shutil_width_function
        self.__stty_width_function = stty_width_function

    def get_or_cutoff(self) -> int:

        terminal_width : Optional[int] = self.__shutil_width_function()

        if terminal_width is None:
            terminal_width = self.__stty_width_function()

        if terminal_width is None:
            terminal_width = self.cutoff_width

        return terminal_width
class CLIValidator:

    '''Handles CLI argument validation.'''

    def validate_package_name(self, package_name : str) -> str:

        '''Returns package_name or raises Exception.'''

        Validator.validate_string(str_val = package_name, str_name = "package_name")

        return package_name
class APFactory():

    '''Encapsulates all the logic related to the creation of a custom instance of argparse.ArgumentParser.'''

    __cli_validator : CLIValidator

    def __init__(self, cli_validator : CLIValidator = CLIValidator()) -> None:
        self.__cli_validator = cli_validator

    def create(self) -> ArgumentParser:

        '''Creates a custom instance of argparse.ArgumentParser.'''

        argument_parser : ArgumentParser = ArgumentParser(description = CLI_DESCRIPTION)

        argument_parser.add_argument(
            *CLISTRING.OPTION_PACKAGENAME_FLAGS,
            dest = CLISTRING.OPTION_PACKAGENAME_DEST,
            required = CLISTRING.OPTION_PACKAGENAME_REQUIRED,
            help = CLISTRING.OPTION_PACKAGENAME_HELP,
            type = self.__cli_validator.validate_package_name)

        argument_parser.add_argument(
            *CLISTRING.OPTION_URLS_FLAGS,
            dest = CLISTRING.OPTION_URLS_DEST,
            required = CLISTRING.OPTION_URLS_REQUIRED,
            help = CLISTRING.OPTION_URLS_HELP,
            action = CLISTRING.OPTION_URLS_ACTION)

        argument_parser.add_argument(
            *CLISTRING.OPTION_FILENAMES_FLAGS,
            dest = CLISTRING.OPTION_FILENAMES_DEST,
            required = CLISTRING.OPTION_FILENAMES_REQUIRED,
            help = CLISTRING.OPTION_FILENAMES_HELP,
            action = CLISTRING.OPTION_FILENAMES_ACTION)

        return argument_parser
class CLIManager():

    '''Collects all the logic related to the CLI management.'''

    __ap_factory : APFactory
    __ascii_banner_manager : AsciiBannerManager
    __metalink_factory : MetaLinkFactory
    __tw_manager : TerminalWindowManager
    __logging_function : Callable[[str], None]

    def __init__(
        self,
        ap_factory : APFactory = APFactory(),
        ascii_banner_manager : AsciiBannerManager = AsciiBannerManager(),
        metalink_factory : MetaLinkFactory = MetaLinkFactory(),
        tw_manager : TerminalWindowManager = TerminalWindowManager(),
        logging_function : Callable[[str], None] = lambda msg : print(msg)) -> None:

        self.__ap_factory = ap_factory
        self.__ascii_banner_manager = ascii_banner_manager
        self.__metalink_factory = metalink_factory
        self.__tw_manager = tw_manager
        self.__logging_function = logging_function

    def __log_ascii_banner(self) -> None:

        """Logs the ascii banner."""

        terminal_width : int = self.__tw_manager.get_or_cutoff()
        ascii_banner : str = self.__ascii_banner_manager.create(PROJECT_VERSION, terminal_width)

        self.__logging_function("")
        self.__logging_function(ascii_banner)
    def __log_namespace(self, args : Namespace) -> None:

        '''Logs the provided args.'''

        for key, value in vars(args).items():
            self.__logging_function(f"{key}: '{value}'")

        self.__logging_function("")

    def run_and_log(self) -> None:

        '''Extract the parameters, build the metalink, and log it.'''

        try:

            self.__log_ascii_banner()

            argument_parser : ArgumentParser = self.__ap_factory.create()
            args : Namespace = argument_parser.parse_args()

            self.__log_namespace(args)

            xml_content : str = self.__metalink_factory.create_metalink4_from_lists(
                package_name = args.package_name,
                urls = args.file_url,
                file_names = args.file_name
            )

            self.__logging_function(xml_content)

        except (Exception, SystemExit) as e:

            if not isinstance(e, SystemExit):
                self.__logging_function(str(e))

# MAIN
def main(): CLIManager().run_and_log()

if __name__ == "__main__":
    main()