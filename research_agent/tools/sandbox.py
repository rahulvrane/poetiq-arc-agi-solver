"""Sandboxed Python execution for statistical analysis and modeling."""

import asyncio
import json
import os
import sys
import tempfile
from typing import Optional, Any

from .utils import generate_id, now_iso


# Template for statistical analysis
ANALYSIS_TEMPLATE = '''
import json
import sys
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge, Lasso
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# User's analysis function
{user_code}

if __name__ == '__main__':
    try:
        data = json.load(sys.stdin)
        df = pd.DataFrame(data.get('rows', data))
        result = analyze(df)
        print(json.dumps({{"ok": True, "result": result}}, default=str))
    except Exception as e:
        print(json.dumps({{"ok": False, "error": str(e)}}))
'''

# Template for model fitting
MODEL_TEMPLATE = '''
import json
import sys
import base64
import pickle
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge, Lasso, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# User's model fitting function
{user_code}

if __name__ == '__main__':
    try:
        data = json.load(sys.stdin)
        df = pd.DataFrame(data.get('rows', data))
        result = fit_model(df)

        # Serialize model if present
        if 'model' in result and result['model'] is not None:
            result['serialized_model'] = base64.b64encode(pickle.dumps(result['model'])).decode()
            del result['model']

        print(json.dumps({{"ok": True, "result": result}}, default=str))
    except Exception as e:
        import traceback
        print(json.dumps({{"ok": False, "error": str(e), "traceback": traceback.format_exc()}}))
'''

# General execution template
GENERAL_TEMPLATE = '''
import json
import sys
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import scipy.stats as stats

# User's code
{user_code}

if __name__ == '__main__':
    try:
        data = json.load(sys.stdin) if not sys.stdin.isatty() else {{}}

        if 'main' in dir():
            result = main(data)
        elif 'run' in dir():
            result = run(data)
        else:
            result = {{"error": "No main() or run() function found"}}

        print(json.dumps({{"ok": True, "result": result}}, default=str))
    except Exception as e:
        import traceback
        print(json.dumps({{"ok": False, "error": str(e), "traceback": traceback.format_exc()}}))
'''


async def python_sandbox(
    code: str,
    input_data: Optional[dict] = None,
    timeout_seconds: float = 30.0,
    template: str = "general",
) -> dict:
    """
    Execute Python code in a sandboxed environment.

    Available libraries: numpy, pandas, scipy, statsmodels, sklearn

    Args:
        code: Python code to execute
        input_data: Optional JSON data passed via stdin
        timeout_seconds: Execution timeout
        template: Which template to use ("general", "analysis", "model")

    Returns:
        Dict with success status, output, and any errors
    """
    templates = {
        "general": GENERAL_TEMPLATE,
        "analysis": ANALYSIS_TEMPLATE,
        "model": MODEL_TEMPLATE,
    }

    template_str = templates.get(template, GENERAL_TEMPLATE)
    script = template_str.format(user_code=code)

    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.py',
        delete=False,
        encoding='utf-8'
    ) as f:
        f.write(script)
        script_path = f.name

    try:
        proc = await asyncio.create_subprocess_exec(
            sys.executable, script_path,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, "PYTHONHASHSEED": "0"},
        )

        input_bytes = json.dumps(input_data or {}).encode() if input_data else b"{}"

        try:
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(input=input_bytes),
                timeout=timeout_seconds
            )
        except asyncio.TimeoutError:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
            return {
                "success": False,
                "error": f"Execution timed out after {timeout_seconds}s",
                "output": None,
                "code": code,
            }

        stdout_str = stdout.decode('utf-8', errors='replace').strip()
        stderr_str = stderr.decode('utf-8', errors='replace').strip()

        if proc.returncode != 0:
            return {
                "success": False,
                "error": stderr_str or stdout_str or f"Process exited with code {proc.returncode}",
                "output": None,
                "code": code,
            }

        try:
            result = json.loads(stdout_str)
            if result.get("ok"):
                return {
                    "success": True,
                    "output": result.get("result"),
                    "error": None,
                    "code": code,
                }
            else:
                return {
                    "success": False,
                    "error": result.get("error", "Unknown error"),
                    "output": None,
                    "traceback": result.get("traceback"),
                    "code": code,
                }
        except json.JSONDecodeError:
            return {
                "success": False,
                "error": f"Failed to parse output as JSON: {stdout_str[:500]}",
                "output": None,
                "stderr": stderr_str,
                "code": code,
            }

    finally:
        try:
            os.unlink(script_path)
        except OSError:
            pass


async def execute_analysis(
    analysis_code: str,
    table_rows: list[dict],
    timeout_seconds: float = 60.0,
) -> dict:
    """
    Execute a statistical analysis on table data.

    Args:
        analysis_code: Python code defining an analyze(df) function
        table_rows: List of row dicts from a DataTable
        timeout_seconds: Execution timeout

    Returns:
        Dict with analysis results
    """
    return await python_sandbox(
        code=analysis_code,
        input_data={"rows": table_rows},
        timeout_seconds=timeout_seconds,
        template="analysis",
    )


async def execute_model(
    model_code: str,
    table_rows: list[dict],
    timeout_seconds: float = 120.0,
) -> dict:
    """
    Execute model fitting code on table data.

    Args:
        model_code: Python code defining a fit_model(df) function
        table_rows: List of row dicts from a DataTable
        timeout_seconds: Execution timeout

    Returns:
        Dict with model fitting results
    """
    return await python_sandbox(
        code=model_code,
        input_data={"rows": table_rows},
        timeout_seconds=timeout_seconds,
        template="model",
    )


# Example analysis code templates for the LLM to use
EXAMPLE_CORRELATION = '''
def analyze(df):
    """Compute correlation between two variables."""
    x = df['VARIABLE_X'].dropna()
    y = df['VARIABLE_Y'].dropna()

    # Align indices
    common_idx = x.index.intersection(y.index)
    x, y = x[common_idx], y[common_idx]

    # Pearson correlation
    r, p = stats.pearsonr(x, y)

    # Confidence interval using Fisher's z
    n = len(x)
    z = np.arctanh(r)
    se = 1 / np.sqrt(n - 3)
    ci_z = (z - 1.96 * se, z + 1.96 * se)
    ci = (np.tanh(ci_z[0]), np.tanh(ci_z[1]))

    # Effect size interpretation
    abs_r = abs(r)
    if abs_r < 0.1:
        effect_interp = "negligible"
    elif abs_r < 0.3:
        effect_interp = "small"
    elif abs_r < 0.5:
        effect_interp = "medium"
    else:
        effect_interp = "large"

    return {
        "test_name": "pearson_correlation",
        "test_statistic": r,
        "p_value": p,
        "effect_size": r,
        "effect_size_type": "r",
        "effect_interpretation": effect_interp,
        "confidence_interval": ci,
        "sample_size": n,
        "interpretation": f"There is a {effect_interp} {'positive' if r > 0 else 'negative'} correlation (r={r:.3f}, p={p:.4f}, 95% CI [{ci[0]:.3f}, {ci[1]:.3f}])."
    }
'''

EXAMPLE_REGRESSION = '''
def analyze(df):
    """Fit a multiple regression model."""
    # Define variables
    y_var = 'TARGET'
    x_vars = ['PREDICTOR1', 'PREDICTOR2']

    # Prepare data
    data = df[[y_var] + x_vars].dropna()
    X = data[x_vars]
    y = data[y_var]

    # Add constant for intercept
    X_const = sm.add_constant(X)

    # Fit OLS
    model = sm.OLS(y, X_const).fit()

    # Extract results
    coefficients = {}
    for var in ['const'] + x_vars:
        coefficients[var] = {
            "estimate": model.params[var],
            "std_error": model.bse[var],
            "t_statistic": model.tvalues[var],
            "p_value": model.pvalues[var],
            "ci_lower": model.conf_int().loc[var, 0],
            "ci_upper": model.conf_int().loc[var, 1],
        }

    return {
        "test_name": "ols_regression",
        "r_squared": model.rsquared,
        "adj_r_squared": model.rsquared_adj,
        "f_statistic": model.fvalue,
        "f_pvalue": model.f_pvalue,
        "coefficients": coefficients,
        "sample_size": len(data),
        "aic": model.aic,
        "bic": model.bic,
        "interpretation": f"The model explains {model.rsquared:.1%} of variance (R²={model.rsquared:.3f}, F={model.fvalue:.2f}, p={model.f_pvalue:.4f})."
    }
'''
