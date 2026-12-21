# GLOBAL MODULES
import os
import sys
import unittest
from argparse import ArgumentParser, Namespace
from io import StringIO
from parameterized import parameterized
from subprocess import CompletedProcess
from typing import Any, Optional
from unittest.mock import MagicMock, Mock, patch

# LOCAL MODULES
sys.path.append(os.path.dirname(__file__).replace('tests', 'src'))
from nwmetalinks import MetaLinkFactory
from nwmetalinkscli import CLISTRING, _MessageCollectionAsciiBannerManager, APFactory
from nwmetalinkscli import AsciiBannerManager, CLIManager, CLIValidator, TerminalWindowManager

# SUPPORT METHODS
# TEST CLASSES
class AsciiBannerManagerTestCase(unittest.TestCase):

    def test_validate_shouldraisevalueerror_whenversionisnone(self) -> None:

        # Arrange
        # Act, Assert
        with self.assertRaises(ValueError) as context:
            AsciiBannerManager()._AsciiBannerManager__validate(version = None) # type: ignore

        self.assertEqual(_MessageCollectionAsciiBannerManager.provided_version_empty_whitespace(), str(context.exception))
    def test_validate_shouldraisevalueerror_whenversioniswhitespace(self) -> None:

        # Arrange
        version : str = " "

        # Act, Assert
        with self.assertRaises(ValueError) as context:
            AsciiBannerManager()._AsciiBannerManager__validate(version = version) # type: ignore

        self.assertEqual(_MessageCollectionAsciiBannerManager.provided_version_empty_whitespace(), str(context.exception))
    def test_createfiglet_shouldreturnexpectedmaxlength_wheninvoked(self) -> None:

        # Arrange
        expected : int = 42

        # Act
        _, max_length = AsciiBannerManager()._AsciiBannerManager__create_figlet() # type: ignore

        # Assert
        self.assertEqual(expected, max_length)
    def test_createframe_shouldreturnexpectedtuple_wheninvoked(self) -> None:

        # Arrange
        version : str = "1.0.0"
        max_length : int = 65

        expected_top_line : str = "*" * 65
        expected_bottom_line : str = "*" * 46 + "Version: 1.0.0" + "*" * 5

        # Act
        top_line, bottom_line = AsciiBannerManager()._AsciiBannerManager__create_frame(version = version, max_length = max_length) # type: ignore

        # Assert
        self.assertEqual(expected_top_line, top_line)
        self.assertEqual(expected_bottom_line, bottom_line)
    def test_createstandard_shouldcallexpectedprivatemethodsandreturnbanner_wheninvoked(self) -> None:

        # Arrange
        ascii_banner_manager : AsciiBannerManager = AsciiBannerManager()
        version : str = "1.0.0"
        max_length : int = 65

        figlet_tpl : tuple = ("ascii_art", max_length)
        frame_tpl : tuple = ("top_border", "bottom_border")

        with patch.object(ascii_banner_manager, "_AsciiBannerManager__validate") as validate, \
                patch.object(ascii_banner_manager, "_AsciiBannerManager__create_figlet", return_value = figlet_tpl) as create_figlet, \
                patch.object(ascii_banner_manager, "_AsciiBannerManager__create_frame", return_value = frame_tpl) as create_frame:

            # Act
            actual : str = ascii_banner_manager.create_standard(version = version)

            # Assert
            validate.assert_called_once_with(version)
            create_figlet.assert_called_once()
            create_frame.assert_called_once_with(version, max_length)

            self.assertIn("top_border", actual)
            self.assertIn("ascii_art", actual)
            self.assertIn("bottom_border", actual)
    def test_createmini_shouldcallexpectedprivatemethodsandreturnminibanner_wheninvoked(self) -> None:

        # Arrange
        ascii_banner_manager : AsciiBannerManager = AsciiBannerManager()
        version : str = "1.0.0"
        expected : str = os.linesep.join([
            "***************",
            "* NWML v1.0.0 *",
            "***************",
            ""
        ])

        with patch.object(ascii_banner_manager, "_AsciiBannerManager__validate") as validate:

            # Act
            actual : str = ascii_banner_manager.create_mini(version = version)

            # Assert
            validate.assert_called_once_with(version)
            self.assertEqual(expected, actual)
    def test_create_shouldreturnstandardbanner_whenterminalwidthisgreaterthanorequaltomaxlength(self) -> None:

        # Arrange
        ascii_banner_manager : AsciiBannerManager = AsciiBannerManager()
        version : str = "1.0.0"
        terminal_width : int = 80
        max_length : int = 43
        figlet_tpl : tuple = ("ascii_art", max_length)
        expected_banner : str = "standard_banner"

        with patch.object(ascii_banner_manager, "_AsciiBannerManager__create_figlet", return_value = figlet_tpl) as create_figlet, \
                patch.object(ascii_banner_manager, "create_standard", return_value = expected_banner) as create_standard:

            # Act
            actual : str = ascii_banner_manager.create(version = version, terminal_width = terminal_width)

            # Assert
            create_figlet.assert_called_once()
            create_standard.assert_called_once_with(version)
            self.assertEqual(expected_banner, actual)
    def test_create_shouldreturnminibanner_whenterminalwidthislessthanmaxlength(self) -> None:

        # Arrange
        ascii_banner_manager : AsciiBannerManager = AsciiBannerManager()
        version : str = "1.0.0"
        terminal_width : int = 30
        max_length : int = 43
        figlet_tpl : tuple = ("ascii_art", max_length)
        expected_banner : str = "mini_banner"

        with patch.object(ascii_banner_manager, "_AsciiBannerManager__create_figlet", return_value = figlet_tpl) as create_figlet, \
                patch.object(ascii_banner_manager, "create_mini", return_value = expected_banner) as create_mini:

            # Act
            actual : str = ascii_banner_manager.create(version = version, terminal_width = terminal_width)

            # Assert
            create_figlet.assert_called_once()
            create_mini.assert_called_once_with(version)
            self.assertEqual(expected_banner, actual)
class TerminalWindowManagerTestCase(unittest.TestCase):

    def test_defaultshutilwidthfunction_shouldreturncolumns_whenshutilissuccessful(self) -> None:

        # Arrange
        expected : int = 80

        with patch("shutil.get_terminal_size") as get_terminal_size:

            get_terminal_size.return_value = os.terminal_size((expected, 24))

            # Act
            actual : Optional[int] = TerminalWindowManager.default_shutil_width_function()

            # Assert
            self.assertEqual(actual, expected)
    def test_defaultshutilwidthfunction_shouldreturnnone_whenexceptionisraised(self) -> None:

        # Arrange
        with patch("nwmetalinkscli.get_terminal_size", side_effect = Exception("Error")):

            # Act
            actual : Optional[int] = TerminalWindowManager.default_shutil_width_function()

            # Assert
            self.assertIsNone(actual)
    def test_defaultsttywidthfunction_shouldreturnwidth_whensttyissuccessful(self) -> None:

        # Arrange
        expected : int = 100

        process : Mock = Mock(spec = CompletedProcess)
        process.stdout = f"  {expected}  \n"

        with patch("subprocess.run", return_value = process) as mock_run:

            # Act
            actual : Optional[int] = TerminalWindowManager.default_stty_width_function()

            # Assert
            mock_run.assert_called_once_with(
                ["/bin/sh", "-c", "stty size | cut -d' ' -f2"],
                capture_output = True,
                text = True,
                check = False,
            )
            self.assertEqual(actual, expected)
    def test_defaultsttywidthfunction_shouldreturnnone_whensttyreturnsnegative(self) -> None:

        # Arrange
        process : Mock = Mock(spec = CompletedProcess)
        process.stdout = "-10\n"

        with patch("subprocess.run", return_value = process):

            # Act
            actual_width : Optional[int] = TerminalWindowManager.default_stty_width_function()

            # Assert
            self.assertIsNone(actual_width)
    def test_defaultsttywidthfunction_shouldreturnnone_whenexceptionisraised(self) -> None:

        # Arrange
        with patch("subprocess.run", side_effect = Exception("Error")):

            # Act
            actual_width : Optional[int] = TerminalWindowManager.default_stty_width_function()

            # Assert
            self.assertIsNone(actual_width)
    def test_init_shouldassignprovidedfunctions_wheninvokedwitharguments(self) -> None:

        # Arrange
        shutil_width_function : Mock = Mock()
        stty_width_function : Mock = Mock()

        # Act
        tw_manager : TerminalWindowManager = TerminalWindowManager(
            shutil_width_function = shutil_width_function,
            stty_width_function = stty_width_function
        )

        # Assert
        self.assertEqual(tw_manager._TerminalWindowManager__shutil_width_function, shutil_width_function)   # type: ignore
        self.assertEqual(tw_manager._TerminalWindowManager__stty_width_function, stty_width_function)       # type: ignore
    def test_init_shouldassigndefaultfunctions_wheninvokedwithoutarguments(self) -> None:

        # Arrange
        tw_manager : TerminalWindowManager = TerminalWindowManager()

        # Assert
        self.assertEqual(tw_manager._TerminalWindowManager__shutil_width_function, TerminalWindowManager.default_shutil_width_function) # type: ignore
        self.assertEqual(tw_manager._TerminalWindowManager__stty_width_function, TerminalWindowManager.default_stty_width_function)     # type: ignore
    def test_getorcutoff_shouldreturnshutilwidth_whenshutilissuccessful(self) -> None:

        # Arrange
        expected : int = 120
        shutil_width_function : Mock = Mock(return_value = expected)
        stty_width_function : Mock = Mock()

        tw_manager : TerminalWindowManager = TerminalWindowManager(
            shutil_width_function = shutil_width_function,
            stty_width_function = stty_width_function
        )

        # Act
        actual : int = tw_manager.get_or_cutoff()

        # Assert
        self.assertEqual(actual, expected)
        shutil_width_function.assert_called_once()
        stty_width_function.assert_not_called()
    def test_getorcutoff_shouldreturnsttywidth_whenshutilfailsandsttyissuccessful(self) -> None:

        # Arrange
        expected : int = 90
        shutil_width_function : Mock = Mock(return_value = None)
        stty_width_function : Mock = Mock(return_value = expected)

        tw_manager : TerminalWindowManager = TerminalWindowManager(
            shutil_width_function = shutil_width_function,
            stty_width_function = stty_width_function
        )

        # Act
        actual : int = tw_manager.get_or_cutoff()

        # Assert
        self.assertEqual(actual, expected)
        shutil_width_function.assert_called_once()
        stty_width_function.assert_called_once()
    def test_getorcutoff_shouldreturncutoffwidth_whenbothfunctionsfail(self) -> None:

        # Arrange
        shutil_width_function : Mock = Mock(return_value = None)
        stty_width_function : Mock = Mock(return_value = None)

        tw_manager : TerminalWindowManager = TerminalWindowManager(
            shutil_width_function = shutil_width_function,
            stty_width_function = stty_width_function
        )

        # Act
        actual : int = tw_manager.get_or_cutoff()

        # Assert
        self.assertEqual(actual, TerminalWindowManager.cutoff_width)
        shutil_width_function.assert_called_once()
        stty_width_function.assert_called_once()
class CLIValidatorTestCase(unittest.TestCase):

    def test_validatepackagename_shouldreturnpackagename_whenvalidpackagename(self) -> None:

        # Arrange
        package_name : str = "NW.MetaLinks"

        # Act
        with patch("nwmetalinks.Validator.validate_string") as validate_string:
            validate_string.return_value = None
            actual : str = CLIValidator().validate_package_name(package_name = package_name)

        # Assert
        self.assertEqual(package_name, actual)
    def test_validatepackagename_shouldraiseexception_wheninvalidpackagename(self) -> None:

        # Arrange
        package_name : str = ""

        # Act, Assert
        with patch("nwmetalinks.Validator") as validator_class:
            validator_instance = validator_class.return_value
            validator_instance.validate_string.side_effect = ValueError("'package_name' cannot be None, empty, or whitespace.")

            with self.assertRaises(ValueError):
                CLIValidator().validate_package_name(package_name = package_name)
class APFactoryTestCase(unittest.TestCase):

    def test_create_shouldreturnexpectedargumentparser_wheninvoked(self) -> None:

        # Arrange
        # Act
        argument_parser : ArgumentParser = APFactory().create()

        # Assert
        self.assertIsInstance(argument_parser, ArgumentParser)

        arguments : list[str] = []
        for action in argument_parser._actions:
            arguments.extend(action.option_strings)

        self.assertIn("--package_name", arguments)
        self.assertIn("--file_url", arguments)
        self.assertIn("--file_name", arguments)
    def test_create_shouldraiseerror_whenrequiredruntimeargumentismissing(self) -> None:

        # Arrange
        args_list : list[str] = CLISTRING.OPTION_PACKAGENAME_FLAGS
        argument_parser : ArgumentParser = APFactory().create()

        # Act, Assert
        with patch("sys.stderr", new_callable = StringIO):
            with self.assertRaises(SystemExit):
                argument_parser.parse_args(args_list)
class CLIManagerTestCase(unittest.TestCase):

    def test_lognamespace_shouldlogallarguments_wheninvoked(self) -> None:

        # Arrange
        args : Namespace = Namespace(package_name = "pkg", urls = ["https://example.com/a.zip"], file_names = ["a.zip"])
        logging_function : MagicMock = MagicMock()
        cli_manager : CLIManager = CLIManager(logging_function = logging_function)

        # Act
        cli_manager._CLIManager__log_namespace(args = args) # type: ignore

        # Assert
        self.assertEqual(logging_function.call_count, 4)
        logging_function.assert_any_call("package_name: 'pkg'")
        logging_function.assert_any_call("urls: '['https://example.com/a.zip']'")
        logging_function.assert_any_call("file_names: '['a.zip']'")
        logging_function.assert_any_call("")
    def test_runandlog_shouldlogexceptionmessage_whenexceptionisraised(self) -> None:

        # Arrange
        expected : str = "Unexpected Error"
        ap_factory : MagicMock = MagicMock(spec = APFactory)
        ap_factory.create.side_effect = Exception(expected)

        logging_function : MagicMock = MagicMock()

        cli_manager : CLIManager = CLIManager(
            ap_factory = ap_factory,
            logging_function = logging_function
        )

        # Act
        cli_manager.run_and_log()

        # Assert
        logging_function.assert_any_call(expected)
    def test_runandlog_shoulddonothing_whensystemexitoccurs(self) -> None:

        # Arrange
        ap_factory : MagicMock = MagicMock(spec = APFactory)
        ap_factory.create.side_effect = SystemExit()

        logging_function : MagicMock = MagicMock()

        cli_manager : CLIManager = CLIManager(
            ap_factory = ap_factory,
            logging_function = logging_function
        )

        # Act
        cli_manager.run_and_log()

        # Assert
        calls : list[Any] = logging_function.call_args_list

        for call in calls:
            self.assertNotIsInstance(call.args[0], SystemExit)

    @parameterized.expand([
        ("pkg", ["https://example.com/a.zip"], ["a.zip"]),
        ("pkg", ["https://example.com/a.zip", "https://example.com/b.zip"], ["a.zip", "b.zip"])
    ])
    def test_runandlog_shouldcallexpectedmethods_wheninvoked(self, package_name : str, urls : list[str], file_names : list[str]) -> None:

        # Arrange
        args : Namespace = Namespace(package_name = package_name, urls = urls, file_names = file_names)
        xml_content : str = "<metalink></metalink>"

        argument_parser : MagicMock = MagicMock(spec = ArgumentParser)
        argument_parser.parse_args.return_value = args

        ap_factory : MagicMock = MagicMock(spec = APFactory)
        ap_factory.create.return_value = argument_parser

        metalink_factory : MagicMock = MagicMock(spec = MetaLinkFactory)
        metalink_factory.create_metalink4_from_lists.return_value = xml_content

        logging_function : MagicMock = MagicMock()

        cli_manager : CLIManager = CLIManager(
            ap_factory = ap_factory,
            metalink_factory = metalink_factory,
            logging_function = logging_function
        )

        # Act
        with patch.object(cli_manager, "_CLIManager__log_ascii_banner") as log_ascii_banner, \
             patch.object(cli_manager, "_CLIManager__log_namespace") as log_namespace:

            cli_manager.run_and_log()

            # Assert
            log_ascii_banner.assert_called_once()
            ap_factory.create.assert_called_once()
            argument_parser.parse_args.assert_called_once()
            log_namespace.assert_called_once_with(args)
            metalink_factory.create_metalink4_from_lists.assert_called_once_with(package_name = package_name, urls = urls, file_names = file_names)
            logging_function.assert_called_with(xml_content)

# MAIN
if __name__ == "__main__":
    result = unittest.main(argv=[''], verbosity=3, exit=False)