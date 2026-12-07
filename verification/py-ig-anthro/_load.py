"""Load mattschoenbauer/Intergrowth_Anthro_AnthroPlus @ 54c8627 and expose its real run_Anthro().
The script runs input() prompts at module level, so we exec only its function definitions and stub
the plotting helpers. run_Anthro() returns the census-CSV fragment exactly as the tool writes it:
', adj_length, BMI, zlen, length_dx, zwei, weight_dx, zwfl, wfl_dx, zbmi, bmi_dx, zhc'."""
import ast, os, subprocess, sys, tempfile
COMMIT = "54c86277a932c76c086249764f9695f00847c158"
SRC = os.environ.get("IG_SRC") or os.path.join(tempfile.gettempdir(), "ig_anthro_src")
if not os.path.isdir(os.path.join(SRC, ".git")):
    subprocess.run(["git", "clone", "-q", "https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus", SRC], check=True)
subprocess.run(["git", "-C", SRC, "-c", "advice.detachedHead=false", "checkout", "-q", COMMIT], check=True)
tree = ast.parse(open(os.path.join(SRC, "IG_Anthro_AP.py")).read())
body = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom))
        and not (isinstance(n, ast.Import) and any(a.name.startswith("matplotlib") for a in n.names))]
NS = {}
exec(compile(ast.Module(body=body, type_ignores=[]), "IG_Anthro_AP.py", "exec"), NS)
NS["Anthro_display"] = lambda *a, **k: None
NS["print"] = lambda *a, **k: None
os.chdir(SRC)  # the script reads its CSV tables relative to cwd

def run_anthro(age_days, sex, lorh, length, weight, hc="", od="n"):
    """sex: 1 = male, 2 = female (the script maps m/f to 1/2 before calling run_Anthro)."""
    out = NS["run_Anthro"](age_days, "", sex, lorh, length, weight, hc, od)
    f = [x.strip() for x in out.split(",")]
    names = ["", "adj_length", "BMI", "zlen", "length_dx", "zwei", "weight_dx", "zwfl", "wfl_dx", "zbmi", "bmi_dx", "zhc"]
    return dict(zip(names, f))
