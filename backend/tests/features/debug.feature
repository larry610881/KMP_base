Feature: Document Management Debug
  Scenario: Document Upload Debug
    Given 有一個有效的 PDF 檔案
    When 使用者上傳此檔案
    Then 系統應該呼叫 "StorageRepository.save" 介面方法
    And 檔案的 Metadata 應該被儲存至 PostgreSQL
