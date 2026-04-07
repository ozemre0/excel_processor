from pathlib import Path
from numbers import Real
import sys

import pandas as pd


def get_runtime_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


RUNTIME_ROOT = get_runtime_root()
SOURCE_DIR = RUNTIME_ROOT / "bireysel"
TARGET_DIR = RUNTIME_ROOT / "takim"


def _to_numeric_series(series: pd.Series) -> pd.Series:
    # Once dogrudan sayiya cevir. Basarili olan degerleri oldugu gibi koru.
    direct_numeric = pd.to_numeric(series, errors="coerce")

    text = series.astype(str).str.strip().str.replace(" ", "", regex=False)
    text = text.replace({"": None, "nan": None, "None": None})

    has_dot = text.str.contains(".", regex=False, na=False)
    has_comma = text.str.contains(",", regex=False, na=False)

    normalized = text.copy()
    both_mask = has_dot & has_comma
    only_comma_mask = (~has_dot) & has_comma

    # 1.234,56 -> 1234.56
    normalized.loc[both_mask] = (
        normalized.loc[both_mask]
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
    )
    # 123,45 -> 123.45
    normalized.loc[only_comma_mask] = normalized.loc[only_comma_mask].str.replace(
        ",", ".", regex=False
    )

    fallback_numeric = pd.to_numeric(normalized, errors="coerce")
    return direct_numeric.where(direct_numeric.notna(), fallback_numeric)


def sum_excel_letter_column(df: pd.DataFrame, letter: str) -> float:
    col_index = ord(letter.upper()) - ord("A")
    if col_index < 0 or col_index >= df.shape[1]:
        return 0.0
    numeric_values = _to_numeric_series(df.iloc[:, col_index])
    return float(numeric_values.sum())


def select_columns_by_letters(df: pd.DataFrame, letters: list[str]) -> pd.DataFrame:
    selected_indices = []
    for letter in letters:
        col_index = ord(letter.upper()) - ord("A")
        if 0 <= col_index < df.shape[1]:
            selected_indices.append(col_index)

    if not selected_indices:
        return pd.DataFrame()

    return df.iloc[:, selected_indices]


def _format_terminal_value(value: object) -> object:
    if pd.isna(value):
        return value
    if isinstance(value, Real) and not isinstance(value, bool):
        as_float = float(value)
        if as_float.is_integer():
            return str(int(as_float))
    return value


def format_df_for_terminal(df: pd.DataFrame) -> pd.DataFrame:
    return df.apply(lambda col: col.map(_format_terminal_value))


def _safe_sheet_name(name: str) -> str:
    invalid_chars = [":", "\\", "/", "?", "*", "[", "]"]
    safe = name
    for ch in invalid_chars:
        safe = safe.replace(ch, "_")
    return safe[:31] if len(safe) > 31 else safe


def build_team_totals_by_okul(df: pd.DataFrame) -> pd.DataFrame:
    # F kolonu okul bilgisini temsil eder.
    okul_index = ord("F") - ord("A")
    i_index = ord("I") - ord("A")
    j_index = ord("J") - ord("A")
    k_index = ord("K") - ord("A")
    l_index = ord("L") - ord("A")
    m_index = ord("M") - ord("A")
    n_index = ord("N") - ord("A")
    o_index = ord("O") - ord("A")
    p_index = ord("P") - ord("A")
    q_index = ord("Q") - ord("A")

    needed = [
        okul_index,
        i_index,
        j_index,
        k_index,
        l_index,
        m_index,
        n_index,
        o_index,
        p_index,
        q_index,
    ]
    if any(idx >= df.shape[1] for idx in needed):
        return pd.DataFrame()

    temp = pd.DataFrame(
        {
            "OKUL": df.iloc[:, okul_index].fillna("").astype(str).str.strip(),
            "I": _to_numeric_series(df.iloc[:, i_index]),
            "J": _to_numeric_series(df.iloc[:, j_index]),
            "K": _to_numeric_series(df.iloc[:, k_index]),
            "L": _to_numeric_series(df.iloc[:, l_index]),
            "M": _to_numeric_series(df.iloc[:, m_index]),
            "N": _to_numeric_series(df.iloc[:, n_index]),
            "O": _to_numeric_series(df.iloc[:, o_index]),
            "P": _to_numeric_series(df.iloc[:, p_index]),
            "Q": _to_numeric_series(df.iloc[:, q_index]),
        }
    )

    normalized_okul = temp["OKUL"].str.lower()
    temp = temp[~normalized_okul.isin(["", "nan", "none"])]
    temp = temp[temp[["O", "P", "Q"]].notna().any(axis=1)]
    if temp.empty:
        return pd.DataFrame()

    # Her okul icin en iyi 3 kisiyi O > P > Q kuralina gore sec.
    temp = temp.sort_values(
        by=["OKUL", "O", "P", "Q"],
        ascending=[True, False, False, False],
        kind="mergesort",
    )
    top3_per_okul = temp.groupby("OKUL", group_keys=False).head(3)

    grouped = top3_per_okul.groupby("OKUL", dropna=False, as_index=False)[
        ["I", "J", "K", "L", "M", "N", "O", "P", "Q"]
    ].sum()
    grouped["KISI_SAYISI"] = top3_per_okul.groupby("OKUL").size().values
    grouped = grouped.fillna(0)
    grouped = grouped.sort_values(
        by=["O", "P", "Q", "OKUL"],
        ascending=[False, False, False, True],
        kind="mergesort",
    ).reset_index(drop=True)
    grouped.insert(0, "SIRA", grouped.index + 1)
    grouped = grouped[
        ["SIRA", "OKUL", "KISI_SAYISI", "I", "J", "K", "L", "M", "N", "O", "P", "Q"]
    ]
    grouped = grouped.rename(
        columns={
            "SIRA": "Sira",
            "OKUL": "Okul",
            "KISI_SAYISI": "Kisi Sayisi",
            "I": "1.Tur",
            "J": "X+10",
            "K": "X",
            "L": "2.Tur",
            "M": "X+10 2.Tur",
            "N": "X 2.Tur",
            "O": "Toplam",
            "P": "Toplam X+10",
            "Q": "Toplam X",
        }
    )
    return grouped


def print_and_write_all_excels(source_dir: Path, target_dir: Path) -> None:
    source_dir.mkdir(parents=True, exist_ok=True)
    target_dir.mkdir(parents=True, exist_ok=True)

    excel_files = sorted(source_dir.glob("*.xlsx")) + sorted(source_dir.glob("*.xls"))
    excel_files = [p for p in excel_files if not p.name.startswith("~$")]
    if not excel_files:
        raise FileNotFoundError(
            f"Excel dosyasi bulunamadi: {source_dir}. "
            "Bireysel Excel dosyalarini bu klasore koyup tekrar deneyin."
        )

    team_sheets: dict[str, pd.DataFrame] = {}

    for excel_path in excel_files:
        print(f"\n===== DOSYA: {excel_path.name} =====")
        all_sheets = pd.read_excel(excel_path, sheet_name=None)

        for sheet_name, df in all_sheets.items():
            print(f"\n--- SHEET: {sheet_name} ---")
            filtered = select_columns_by_letters(df, ["C", "F", "O", "P", "Q"])
            if filtered.empty:
                print("C/F/O/P/Q kolonlari bu sheet'te bulunamadi.")
            else:
                print(format_df_for_terminal(filtered).to_string(index=False))

            team_totals = build_team_totals_by_okul(df)
            if team_totals.empty:
                print("Takim toplamlari hesaplanamadi (OKUL/O/P/Q verisi yok).")
                team_totals_to_write = pd.DataFrame(
                    {"Bilgi": ["Bu tabloda takim toplami hesaplanamadi."]}
                )
            else:
                print("\nTakim Toplamlari (OKUL bazli):")
                print(format_df_for_terminal(team_totals).to_string(index=False))
                team_totals_to_write = team_totals

            base_sheet_key = _safe_sheet_name(f"{sheet_name}_takim")
            sheet_key = base_sheet_key
            suffix = 1
            while sheet_key in team_sheets:
                sheet_key = _safe_sheet_name(f"{base_sheet_key}_{suffix}")
                suffix += 1
            team_sheets[sheet_key] = team_totals_to_write

        print("\nBilgi: Ham veri kopyasi olusturulmuyor, sadece takim dosyasi uretiliyor.")

    team_output_path = target_dir / "takim_toplamlari.xlsx"

    def _write_team_workbook(path: Path) -> None:
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            if not team_sheets:
                pd.DataFrame(
                    {"Bilgi": ["Takim toplami hesaplanacak veri bulunamadi."]}
                ).to_excel(writer, sheet_name="TakimToplamlari", index=False)
            else:
                for sheet_name, team_df in team_sheets.items():
                    team_df.to_excel(writer, sheet_name=sheet_name, index=False)

    try:
        _write_team_workbook(team_output_path)
        print(f"Takim toplamlari dosyasi yazildi: {team_output_path}")
    except PermissionError:
        fallback_path = target_dir / "takim_toplamlari_yeni.xlsx"
        _write_team_workbook(fallback_path)
        print(
            "takim_toplamlari.xlsx dosyasi kullanimda oldugu icin "
            f"alternatif dosyaya yazildi: {fallback_path}"
        )


def main() -> None:
    print_and_write_all_excels(SOURCE_DIR, TARGET_DIR)


if __name__ == "__main__":
    main()
