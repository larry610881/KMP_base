from abc import ABC, abstractmethod
from typing import BinaryIO, Dict, Any, Optional

class StorageRepository(ABC):
    """
    文件儲存儲存庫介面 (Interface)。
    
    此介面定義了文件儲存的抽象行為，允許系統在不同的儲存實作之間切換
    (例如：本地磁碟、S3、或是未來的向量資料庫 RAG 整合)，
    而無需修改核心業務邏輯。
    """

    @abstractmethod
    def save(self, filename: str, file_obj: BinaryIO, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        儲存檔案。

        Args:
            filename (str): 檔案名稱 (包含副檔名)。
            file_obj (BinaryIO): 檔案物件 (Binary stream)。
            metadata (Optional[Dict[str, Any]]): 檔案的額外元數據 (例如：作者、標籤、向量嵌入所需的 context)。

        Returns:
            str: 儲存後的檔案路徑或唯一識別碼 (File ID / Key)。
        """
        pass

    @abstractmethod
    def get(self, file_id: str) -> BinaryIO:
        """
        讀取檔案。

        Args:
            file_id (str): 檔案的唯一識別碼 (由 save 方法返回)。

        Returns:
            BinaryIO: 檔案物件串流。
        """
        pass

    @abstractmethod
    def delete(self, file_id: str) -> bool:
        """
        刪除檔案。

        Args:
            file_id (str): 檔案的唯一識別碼。

        Returns:
            bool: 刪除是否成功。
        """
        pass
