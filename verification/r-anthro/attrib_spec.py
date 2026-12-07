TOL = 0.0051   # anthro rounds every z to 2 dp; judge against exact WHO with a 2-dp tolerance
CAUSES = [
 ("A1 NA at age >= 60.0 months (age_days/30.4375 >= 60)", {"age_max": "anthro"}, None, None),
 ("A2 standing height < 9 months: no +0.7 cm", {"adjust": "anthro9mo"}, None, None),
 ("A3 trunc(lenhei*10+1) interpolation bracket", {"wl_interp": "trunc_bug"}, None, ["whz"]),
 ("A4 weight 0 / length <= 0 accepted in WFL/BMI", None, lambda r: r.get("tag", "").startswith("missing"), ["whz", "baz"]),
 ("R  2-dp output rounding (WHO software convention)", {"out_round": "2"}, None, None),
]
