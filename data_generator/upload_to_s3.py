import os
from pathlib import Path
import boto3
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

BUCKET = (os.getenv("S3_BUCKET") or "fnb-lakehouse-raw-dafa-2026").strip()
REGION = (os.getenv("AWS_REGION") or "ap-southeast-2").strip()
ACCESS_KEY_ID = (os.getenv("AWS_ACCESS_KEY_ID") or "").strip()
SECRET_ACCESS_KEY = (os.getenv("AWS_SECRET_ACCESS_KEY") or "").strip()

if not ACCESS_KEY_ID or not SECRET_ACCESS_KEY:
    raise ValueError("AWS_ACCESS_KEY_ID dan AWS_SECRET_ACCESS_KEY wajib diisi di .env")

s3 = boto3.client(
    "s3",
    region_name=REGION,
    aws_access_key_id=ACCESS_KEY_ID,
    aws_secret_access_key=SECRET_ACCESS_KEY,
)


def upload_file(local_path: Path, s3_key: str) -> None:
    if not local_path.exists():
        raise FileNotFoundError(f"File lokal tidak ditemukan: {local_path}")
    s3.upload_file(str(local_path), BUCKET, s3_key)
    print(f"[OK] s3://{BUCKET}/{s3_key}")


def upload_folder(local_dir: Path, prefix: str) -> int:
    if not local_dir.exists():
        print(f"[SKIP] Folder tidak ditemukan: {local_dir}")
        return 0

    count = 0
    for file_path in sorted(local_dir.rglob("*")):
        if file_path.is_file():
            rel = file_path.relative_to(local_dir).as_posix()
            s3_key = f"{prefix.rstrip('/')}/{rel}"
            upload_file(file_path, s3_key)
            count += 1
    return count


def find_output_root() -> Path:
    candidates = [
        BASE_DIR / "data" / "raw",
        BASE_DIR / "data" / "output",
        BASE_DIR / "output",
        BASE_DIR / "data_output",
        Path(__file__).resolve().parent / "output",
    ]
    for path in candidates:
        if path.exists():
            return path
    return candidates[0]


if __name__ == "__main__":
    resp = s3.list_objects_v2(Bucket=BUCKET, Prefix="landing/", MaxKeys=50)
    print("Existing keys:", [obj["Key"] for obj in resp.get("Contents", [])])

    output_root = find_output_root()
    print("Output root:", output_root)

    uploaded = 0
    uploaded += upload_folder(output_root / "master", "landing/master")
    uploaded += upload_folder(output_root / "daily", "landing/daily")
    uploaded += upload_folder(output_root / "settlement", "landing/settlement")

    print(f"Total uploaded files: {uploaded}")