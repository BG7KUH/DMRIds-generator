# DMRIds CSV converters

`convert_user_select.py` converts `user.csv` into `DMRIds-select.dat`.

Default output format:

`RADIO_ID<TAB>CALLSIGN<TAB>FIRST_NAME LAST_NAME<TAB>COUNTRY_CODE`

Default filter:

- `HK`
- `CN`
- `MO`
- `MY`

Usage:

```bash
python convert_user_select.py
python convert_user_select.py user.csv -o DMRIds-select.dat --countries HK,CN,MO,MY,SG
```

You can extend the filter with country codes or country names. The converter
uses the shared country-name resolver from `convert_user_csv.py`.