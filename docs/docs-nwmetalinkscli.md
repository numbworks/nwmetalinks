# nwmetalinkscli
Contact: numbworks@gmail.com

## Revision History

| Date | Author | Description |
|---|---|---|
| 2026-12-21| numbworks | Created. |
| 2026-12-21 | numbworks | Last updated (v1.1.0). |

## Introduction

`nwmetalinkscli` is a command-line application built on the top of `nwmetalinks`.

## CLI Reference

| Option | Default |
|---|---|
|--project_name | - |
|--file_name | - |
|--file_url  | - |

## Examples

Run it against multiple `file_url` / `file_name` pairs:

```sh
root@e584fefc57f0:/# alias nwml="python src/nwmetalinkscli.py"
root@e584fefc57f0:/# nwml \
	--package_name "SomePackageName" \
	--file_url "http://something.com/file1.zip" \
	--file_url "http://something.com/file2.zip" \
	--file_name "something_file1.zip" \
	--file_name "something_file2.zip"
```

```
******************************************
'##::: ##:'##:::::'##:'##::::'##:'##::::::
 ###:: ##: ##:'##: ##: ###::'###: ##::::::
 ####: ##: ##: ##: ##: ####'####: ##::::::
 ## ## ##: ##: ##: ##: ## ### ##: ##::::::
 ##. ####: ##: ##: ##: ##. #: ##: ##::::::
 ##:. ###: ##: ##: ##: ##:... ##: ##::::::
 ##::. ##:. ###. ###:: ##:::: ##: ########
..::::..:::...::...:::..:::::..::........:
***********************Version: 1.1.0*****

package_name: 'SomePackageName'
file_url: '['http://something.com/file1.zip', 'http://something.com/file2.zip']'
file_name: '['something_file1.zip', 'something_file2.zip']'

<?xml version="1.0" encoding="utf-8"?>
<metalink xmlns="urn:ietf:params:xml:ns:metalink" version="4.0">
  <identity>SomePackageName</identity>
  <file name="something_file1.zip">
    <url>http://something.com/file1.zip</url>
  </file>
  <file name="something_file2.zip">
    <url>http://something.com/file2.zip</url>
  </file>
</metalink>
```

## Markdown Toolset

Suggested toolset to view and edit this Markdown file:

- [Visual Studio Code](https://code.visualstudio.com/)
- [Markdown Preview Enhanced](https://marketplace.visualstudio.com/items?itemName=shd101wyy.markdown-preview-enhanced)
- [Markdown PDF](https://marketplace.visualstudio.com/items?itemName=yzane.markdown-pdf)