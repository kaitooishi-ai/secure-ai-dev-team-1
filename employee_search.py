"""社員検索の安全な実装案。

研修用の架空システム向けです。
テーブル名・列名などは未確認のため、employees テーブルの仮設計に基づいています。
"""

from dataclasses import dataclass
from typing import Protocol
import sqlite3


class SearchPrincipal(Protocol):
    """認証・認可ミドルウェアがサーバー側で設定する情報。"""

    authorized_department_id: int


@dataclass(frozen=True)
class EmployeeHit:
    """閲覧を許可する最小項目のみ。"""

    full_name: str
    business_email: str


class InvalidSearchInput(ValueError):
    """検索名または件数が不正。"""


class EmployeeSearchUnavailable(RuntimeError):
    """データベース障害などで検索を完了できなかった。"""


def search_employees(
    conn: sqlite3.Connection,
    principal: SearchPrincipal,
    name: str,
    limit: int,
) -> list[EmployeeHit]:
    """認可済みの自部署に限定して社員を検索する。

    戻り値が空なら検索0件です。
    入力不正は InvalidSearchInput、障害は EmployeeSearchUnavailable を返します。
    """
    if not isinstance(name, str):
        raise InvalidSearchInput("検索名が不正です")

    normalized_name = name.strip()
    if not normalized_name or len(normalized_name) > 100:
        raise InvalidSearchInput("検索名が不正です")

    # bool は int のサブクラスなので、厳密に型を確認する。
    if type(limit) is not int or not 1 <= limit <= 100:
        raise InvalidSearchInput("件数が不正です")

    department_id = principal.authorized_department_id
    if type(department_id) is not int or department_id <= 0:
        raise PermissionError("有効な部署スコープがありません")

    # LIKE のワイルドカードを検索文字として扱う。
    escaped_name = (
        normalized_name
        .replace("!", "!!")
        .replace("%", "!%")
        .replace("_", "!_")
    )

    sql = """
        SELECT full_name, business_email
        FROM employees
        WHERE department_id = ?
          AND full_name LIKE ? ESCAPE '!'
        LIMIT ?
    """

    try:
        rows = conn.execute(sql, (department_id, f"%{escaped_name}%", limit)).fetchall()
    except sqlite3.Error:
        # 個人を識別できる検索値やSQL例外詳細はログへ残さない。
        raise EmployeeSearchUnavailable("社員検索を完了できませんでした") from None

    return [
        EmployeeHit(full_name=row[0], business_email=row[1])
        for row in rows
    ]
