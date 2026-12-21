% nwml

# NAME
nwml - creates MetaLink v4 strings

# SYNOPSIS
**nwml** [options]

# DESCRIPTION
**nwml** is a CLI application that creates MetaLink v4 strings from user-provided URLs and their corresponding filenames.

# OPTIONS

**--project_name**
Includes the name of the package/identity for the metalink.

**--file_name**
Includes one or multiple download URLs.

**--file_url**
Includes one or multiple filenames corresponding to the download URLs.

*--help, -h*
Shows help and usage information.

# EXAMPLES

**Run it against multiple `file_url` / `file_name` pairs:**

```text
nwml \
	--package_name "SomePackageName" \
	--file_url "http://something.com/file1.zip" \
	--file_url "http://something.com/file2.zip" \
	--file_name "something_file1.zip" \
	--file_name "something_file2.zip"
```

# AUTHOR
numbworks (numbworks@gmail.com)