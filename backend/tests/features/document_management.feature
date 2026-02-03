# -*- coding: utf-8 -*-
Feature: 文件管理 (可擴充儲存層)
  為了管理知識庫中的文件並支援未來遷移至向量資料庫
  作為使用者
  我希望能上傳並儲存文件，且系統需透過抽象介面處理儲存邏輯

  Scenario: 文件上傳 (介面合約)
    Given 有一個有效的 PDF 檔案
    When 使用者上傳此檔案
    Then 系統應該呼叫 "StorageRepository.save" 介面方法
    And 檔案的 Metadata 應該被儲存至 PostgreSQL
