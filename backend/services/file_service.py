import os
import pandas as pd
import json
from typing import Dict, Any, List
import re

UPLOAD_DIR = "/tmp/neuroguard_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def process_uploaded_file(filename: str, content: bytes) -> Dict[str, Any]:
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(content)

    ext = filename.lower().split(".")[-1]
    result = {
        "filename": filename,
        "size_bytes": len(content),
        "extension": ext,
        "filepath": filepath,
        "preview": "",
        "metadata": {}
    }

    if ext == "csv":
        try:
            df = pd.read_csv(filepath, nrows=100)
            result["preview"] = df.head(5).to_string()
            result["metadata"] = {
                "rows": len(df),
                "columns": list(df.columns),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "null_counts": df.isnull().sum().to_dict(),
                "sample_values": {col: df[col].dropna().head(3).tolist() for col in df.columns[:10]}
            }
        except Exception as e:
            result["preview"] = f"Error reading CSV: {str(e)}"

    elif ext in ["py", "js", "java", "ts", "go", "rb", "php"]:
        try:
            text = content.decode("utf-8", errors="replace")
            result["preview"] = text[:2000]
            result["metadata"] = {
                "language": ext,
                "lines": text.count("\n"),
                "has_imports": bool(re.search(r"^import|^from|^require", text, re.MULTILINE)),
                "has_sql": bool(re.search(r"SELECT|INSERT|UPDATE|DELETE", text, re.IGNORECASE)),
                "has_network": bool(re.search(r"requests\.|fetch\(|http\.", text, re.IGNORECASE)),
                "has_crypto": bool(re.search(r"hashlib|crypto|encrypt|decrypt|md5|sha", text, re.IGNORECASE))
            }
        except Exception as e:
            result["preview"] = f"Error reading code file: {str(e)}"

    elif ext == "txt":
        try:
            text = content.decode("utf-8", errors="replace")
            result["preview"] = text[:2000]
            result["metadata"] = {"lines": text.count("\n"), "chars": len(text)}
        except Exception as e:
            result["preview"] = f"Error reading text: {str(e)}"

    elif ext == "pdf":
        result["preview"] = f"[PDF file: {filename}, {len(content)} bytes — text extraction requires PyPDF2]"
        result["metadata"] = {"format": "pdf"}

    return result

def get_preloaded_datasets() -> List[Dict[str, Any]]:
    datasets = []
    dataset_dir = "/app/datasets"
    if not os.path.exists(dataset_dir):
        dataset_dir = "datasets"
    for fname in os.listdir(dataset_dir):
        if fname.endswith(".csv"):
            fpath = os.path.join(dataset_dir, fname)
            try:
                df = pd.read_csv(fpath, nrows=20)
                datasets.append({
                    "filename": fname,
                    "filepath": fpath,
                    "preview": df.head(3).to_string(),
                    "metadata": {
                        "rows": len(pd.read_csv(fpath)),
                        "columns": list(df.columns)
                    }
                })
            except Exception as e:
                datasets.append({"filename": fname, "error": str(e)})
    return datasets
