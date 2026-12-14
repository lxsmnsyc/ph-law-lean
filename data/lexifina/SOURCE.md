# lexifina law list

`laws.csv` is `data/laws.csv` from https://github.com/lexifina/philippines-law, fetched without change from raw.githubusercontent.com at this commit:

- Commit: `204a42f73a4b6e5cbf184f95b1bb145fc5a13b1c`
- SHA-256 of `laws.csv`: `09d676f6e1f2c7d36f3d77959f483f205699753afe31059125cfe7a3bf6bb079`
- Rows: 19,191 (one per law or decree)
- Licence: the repository says its data is public domain.

Columns: `key`, `label`, `kind`, `title`, `enacted`, `published`, `in_force_days`, `commits`, `url`. `in_force_days` is the day the law took effect, or several days separated by `;`. Its README, section "Dates", gives the rule: the day follows the law's own effectivity clause and the publication the Supreme Court E-Library cites.

The file is data. `tools/dates_check.py` reads it with `csv`; nothing in it is executed. `tests/test_dates_check.py` checks the hash.
