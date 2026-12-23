
# Class Diagram
```mermaid
classDiagram

    class Customer {
        +int id
        +string name
        +string phone
        +string address
    }

    class LaundryServiceModel {
        +int id
        +string name
        +float price_per_kg
    }

    class Order {
        +int id
        +string order_code
        +int customer_id
        +int service_id
        +float weight_kg
        +string status
        +float total_price
    }

    class Payment {
        +int id
        +int order_id
        +float amount
        +string method
        +string payment_status
    }

    class AuditLog {
        +int id
        +string ip_address
        +string endpoint
        +int status_code
        +string activity
    }

    Customer "1" --> "0..*" Order
    LaundryServiceModel "0..1" --> "0..*" Order
    Order "1" --> "0..*" Payment

    class ILogTracker {
        <<interface>>
        +record_log(entry)
        +get_frequency_by_status()
    }

    class MemoryLogTracker
    ILogTracker <|.. MemoryLogTracker

    class IAIEvaluator {
        <<interface>>
        +evaluate(payload)
    }

    class MockAIEvaluator {
        +evaluate(payload)
    }

    IAIEvaluator <|.. MockAIEvaluator

    class AIEvaluatorService {
        +evaluate(payload)
    }

    AIEvaluatorService --> IAIEvaluator

    class LaundryRepository
    class LaundryService

    LaundryService --> LaundryRepository

    class ReportService
    class TextReport
    class DetailedReport

    ReportService --> TextReport
    ReportService --> DetailedReport

    class CsvExporter
    class JsonExporter
    class ExportService

    ExportService --> CsvExporter
    ExportService --> JsonExporter
```
