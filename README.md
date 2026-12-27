# Introduction #

This is a generic Python 3 command-line script. It integrates:

* Command-line switches
* Logging framework
* INI configuration files

Future features will include:

* Executable generation
* NSIS installer

## Reading configuration values

Add an application section alongside the logging settings in `cfg/defaults.cfg`
or a file passed to `--cfgfile`.

```ini
[app]
options = {"enabled": true, "retries": 3}
ratio = +.5
name = example project
```

Use `getvalue` to try JSON, then `float`, then `int`. Other values stay as
text. Regular `get` and bracket lookups still return strings.

```python
config.getvalue("app", "options")  # {"enabled": True, "retries": 3}
config["app"].getvalue("ratio")    # 0.5
config["app"].getvalue("name")     # "example project"
```

For literal percent signs, pass `raw=True` to skip INI interpolation.
