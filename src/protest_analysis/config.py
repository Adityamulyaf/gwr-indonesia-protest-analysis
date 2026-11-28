"""Single source of truth for the model specification."""

# Explanatory variables (see research/variable_selection/README.md for theory and references).
X = ["log_kepadatan", "ibukota_prov", "p_miskin", "tpt", "rls", "log_pengeluaran", "p_muda"]

LABELS = {
    "const": "Intersep",
    "log_laju": "log(laju protes per 100 ribu + 1)",
    "log_kepadatan": "Kepadatan penduduk (log)",
    "ibukota_prov": "Ibu kota provinsi",
    "p_miskin": "Penduduk miskin (%)",
    "tpt": "Tingkat pengangguran terbuka (%)",
    "rls": "Rata-rata lama sekolah (tahun)",
    "log_pengeluaran": "Pengeluaran per kapita (log)",
    "p_muda": "Penduduk umur 15–24 tahun (%)",
}

# Y: ACLED Protests + Violent demonstration (sub-event of Riots; Mob violence excluded),
# allocated with policy "enhanced". Protests only is kept as a sensitivity check.
Y_MAIN = "Protests_Violent_demonstration"
Y_SENSITIVITY = "Protests"

SEED = 2025
