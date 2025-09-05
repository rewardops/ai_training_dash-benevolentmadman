"""
Database Schema Knowledge for ReAct Agent

This module provides comprehensive knowledge about the database schema structure
for the ReAct agent to generate accurate SQL queries.
"""

# Core business entities and their relationships
DATABASE_SCHEMA = {
    "orders": {
        "description": "Main order records",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique order identifier",
            "external_id": "varchar(15) UNIQUE NOT NULL - External order reference",
            "fulfillment_status": "varchar(255) - Order fulfillment state",
            "payment_status": "varchar(255) - IMPORTANT: Payment processing state (values include 'PAID', 'PENDING', etc.)",
            "created_at": "timestamp with time zone - Order creation time",
            "updated_at": "timestamp with time zone - Last modification time",
            "program_id": "bigint NOT NULL - Links to programs table (determines which program order belongs to)",
            "program_currency": "varchar(3) - Currency code for the program",
            "points_conversion_ratio": "numeric(19,4) - Points to currency conversion",
            "payment_status_notes": "text - Additional payment information",
            "program_order_code": "varchar(255) - Program-specific order code",
            "preflight": "boolean DEFAULT false - Pre-flight check status",
            "placed": "boolean DEFAULT false - Order placement status",
            "operator_code": "varchar - Operator identifier",
            "fulfillment_status_notes": "text - Fulfillment details",
            "creator_id": "integer - User who created the order",
            "creator_type": "varchar - Type of creator entity",
            "processing": "boolean DEFAULT false - Processing status",
            "original_params": "jsonb - Original order parameters",
            "fully_created": "boolean DEFAULT false - Complete creation status",
            "payment_captured": "boolean DEFAULT false - Payment capture status",
            "processing_payment_status": "varchar - Processing payment state",
            "processing_fulfillment_status": "varchar - Processing fulfillment state",
            "payment_preauthed": "boolean - Pre-authorization status",
            "processing_at": "timestamp - Processing timestamp",
            "payment_reference_code": "varchar - Payment reference",
            "fraud_reference_code": "varchar - Fraud check reference",
            "earn_status": "varchar(30) - Earnings status",
            "coupon_id": "integer - Applied coupon identifier",
            "fraud_notes": "varchar - Fraud check notes",
            "purchased_at": "timestamp with time zone - Purchase timestamp",
            "order_notes": "text - Additional order notes",
            "affiliate_session_id": "uuid - Affiliate tracking",
            "order_source": "varchar - Order origin source"
        },
        "indexes": [
            "external_id (UNIQUE)",
            "created_at",
            "updated_at",
            "fulfillment_status",
            "payment_status",
            "program_id",
            "program_id, program_order_code (UNIQUE)",
            "program_order_code",
            "affiliate_session_id"
        ],
        "foreign_keys": {
            "program_id": "programs(id) - CRITICAL: determines which program the order belongs to",
            "affiliate_session_id": "affiliate_sessions(id)"
        }
    },

    "programs": {
        "description": "Reward programs - central to determining order categorization",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique program identifier",
            "company_id": "bigint NOT NULL - Links to companies table",
            "name": "varchar(255) NOT NULL - Program name",
            "description": "varchar(1024) - Program description",
            "abbreviation": "varchar(255) UNIQUE NOT NULL - Program abbreviation",
            "code": "varchar UNIQUE NOT NULL - Program code",
            "is_active": "boolean DEFAULT true NOT NULL - Active status",
            "created_at": "timestamp with time zone NOT NULL - Creation time",
            "updated_at": "timestamp with time zone NOT NULL - Last update"
        },
        "indexes": [
            "abbreviation (UNIQUE)",
            "company_id, code (UNIQUE)",
            "company_id, name (UNIQUE)"
        ]
    },

    "order_items": {
        "description": "Individual items within orders - belongs to order_suppliers",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique item identifier",
            "order_id": "bigint NOT NULL - Links to orders table",
            "order_supplier_id": "bigint NOT NULL - Links to order_suppliers table",
            "supplier_item_variant_id": "bigint - Links to supplier_item_variants",
            "external_id": "varchar(255) UNIQUE NOT NULL - External item reference",
            "fulfillment_status": "varchar(30) - Item fulfillment status",
            "payment_status": "varchar - Item payment status",
            "created_at": "timestamp with time zone - Creation time",
            "updated_at": "timestamp with time zone - Last update",
            "serialized_item": "jsonb DEFAULT '{}' - CRITICAL: Contains item data structure (supplier -> item_variant -> item) with business classification",
            "name": "jsonb DEFAULT '{}' - Item name in multiple languages",
            "description": "jsonb DEFAULT '{}' - Item description"
        },
        "indexes": [
            "external_id (UNIQUE)",
            "order_id",
            "order_supplier_id",
            "supplier_item_variant_id",
            "fulfillment_status",
            "payment_status"
        ],
        "foreign_keys": {
            "order_id": "orders(id)",
            "order_supplier_id": "order_suppliers(id) - CRITICAL: order_items belong to order_suppliers"
        }
    },

    "order_suppliers": {
        "description": "Suppliers associated with specific orders - intermediary between orders and suppliers",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique order supplier identifier",
            "order_id": "bigint NOT NULL - Links to orders table",
            "supplier_id": "bigint NOT NULL - Links to suppliers table",
            "created_at": "timestamp with time zone - Creation time",
            "updated_at": "timestamp with time zone - Last update",
            "external_supplier_order_code": "varchar - External supplier order reference",
            "supplier_order_status": "varchar - Supplier-specific order status"
        },
        "indexes": [
            "order_id",
            "supplier_id",
            "order_id, supplier_id (UNIQUE)"
        ],
        "foreign_keys": {
            "order_id": "orders(id)",
            "supplier_id": "suppliers(id) - CRITICAL: order_suppliers belong to suppliers"
        }
    },

    "order_item_amounts": {
        "description": "Financial amounts associated with order items - CRITICAL: Different amount types for different order categories",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique amount identifier",
            "order_item_id": "bigint NOT NULL - Links to order_items table",
            "type": "varchar NOT NULL - IMPORTANT: Amount type (RETAIL_VALUE for standard/points burn, MEMBER_PAID_ITEM for affiliate/points earn, tax, shipping, etc.)",
            "currency_code": "varchar(20) NOT NULL - Currency code",
            "amount_subunit": "bigint DEFAULT 0 NOT NULL - Amount in subunits (divide by 100 for dollars)",
            "exchange_rate": "numeric(11,4) DEFAULT 0.0 NOT NULL - Exchange rate",
            "created_at": "timestamp NOT NULL - Creation time",
            "updated_at": "timestamp NOT NULL - Last update"
        },
        "indexes": [
            "order_item_id",
            "order_item_id, type, currency_code"
        ],
        "foreign_keys": {
            "order_item_id": "order_items(id) ON DELETE CASCADE"
        },
        "business_rules": [
            "RETAIL_VALUE: Used for standard orders (points burn/spend)",
            "MEMBER_PAID_ITEM: Used for affiliate orders (points earn)",
            "Different amount types represent different business transaction types"
        ]
    },

    "order_fulfillment_amounts": {
        "description": "Fulfillment-related amounts for orders",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique fulfillment amount identifier",
            "order_id": "bigint NOT NULL - Links to orders table",
            "type": "varchar NOT NULL - Fulfillment amount type (shipping, handling, etc.)",
            "currency_code": "varchar(20) NOT NULL - Currency code",
            "amount_subunit": "bigint DEFAULT 0 NOT NULL - Amount in subunits (divide by 100 for dollars)",
            "exchange_rate": "numeric(11,4) DEFAULT 0.0 NOT NULL - Exchange rate",
            "created_at": "timestamp NOT NULL - Creation time",
            "updated_at": "timestamp NOT NULL - Last update"
        },
        "indexes": [
            "order_id",
            "order_id, type, currency_code"
        ],
        "foreign_keys": {
            "order_id": "orders(id) ON DELETE CASCADE"
        }
    },

    "suppliers": {
        "description": "Product suppliers",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique supplier identifier",
            "company_id": "bigint NOT NULL - Links to companies table",
            "name": "varchar(50) NOT NULL - Supplier name",
            "code": "varchar UNIQUE NOT NULL - Supplier code",
            "is_active": "boolean DEFAULT true NOT NULL - Active status",
            "created_at": "timestamp with time zone NOT NULL - Creation time",
            "updated_at": "timestamp with time zone NOT NULL - Last update"
        },
        "indexes": [
            "company_id",
            "name",
            "company_id, code (UNIQUE)",
            "is_active"
        ]
    },

    "items": {
        "description": "Base items - have types which are important for categorization",
        "columns": {
            "id": "bigint PRIMARY KEY - Unique item identifier",
            "name": "varchar NOT NULL - Item name",
            "description": "text - Item description",
            "type": "varchar NOT NULL - IMPORTANT: Item type (gift_card, physical_product, digital, etc.)",
            "category": "varchar - Item category",
            "is_active": "boolean DEFAULT true - Active status",
            "created_at": "timestamp with time zone - Creation time",
            "updated_at": "timestamp with time zone - Last update"
        },
        "indexes": [
            "type",
            "category",
            "is_active"
        ]
    }
}

# Key business relationships
SCHEMA_RELATIONSHIPS = {
    "order_flow": [
        "orders -> order_items (one-to-many)",
        "orders -> order_suppliers (one-to-many)",
        "orders -> order_fulfillment_amounts (one-to-many)",
        "order_items -> order_item_amounts (one-to-many)",
        "order_items -> order_suppliers (many-to-one) - CRITICAL: order_items belong to order_suppliers",
        "order_suppliers -> suppliers (many-to-one) - CRITICAL: order_suppliers belong to suppliers"
    ],

    "program_structure": [
        "programs -> orders (one-to-many) - CRITICAL: orders.program_id determines which program order belongs to"
    ],

    "item_hierarchy": [
        "suppliers -> order_suppliers (one-to-many)",
        "order_suppliers -> order_items (one-to-many)",
        "order_items.serialized_item contains: supplier_item_variant -> item_variant -> item",
        "items.type is IMPORTANT for categorization"
    ],

    "financial_structure": [
        "order_items -> order_item_amounts (one-to-many)",
        "orders -> order_fulfillment_amounts (one-to-many)"
    ]
}

# Common query patterns
COMMON_QUERY_PATTERNS = {
    "count_queries": {
        "description": "Simple count queries for table record totals",
        "key_tables": ["orders", "suppliers", "programs", "order_items"],
        "sql_templates": [
            "SELECT COUNT(*) as total_count FROM orders",
            "SELECT COUNT(*) as total_count FROM suppliers WHERE is_active = true",
            "SELECT COUNT(*) as total_count FROM programs WHERE is_active = true",
            "SELECT COUNT(*) as total_count FROM order_items"
        ]
    },

    "order_type_analysis": {
        "description": "Order categorization by item type with CORRECT business logic and amount types",
        "key_tables": ["orders", "order_items", "order_item_amounts", "suppliers", "order_suppliers"],
        "business_rules": [
            "Standard Orders (Points Burn): serialized_item->'supplier'->'item_variant'->'item'->>'type' NOT IN ('affiliate', 'affiliate_with_variable_category') AND amount type = 'RETAIL_VALUE'",
            "Affiliate Orders (Points Earn): serialized_item->'supplier'->'item_variant'->'item'->>'type' IN ('affiliate', 'affiliate_with_variable_category') AND amount type = 'MEMBER_PAID_ITEM'",
            "Different amount types represent different business transaction flows"
        ],
        "sql_templates": [
            """
            -- Comprehensive order type analysis with CTEs
            WITH standard_orders AS (
              SELECT
                'Points Spend' as order_type,
                COUNT(DISTINCT o.id) as order_count,
                COUNT(DISTINCT oi.id) as item_count,
                SUM(COALESCE(oia.amount_subunit, 0)) / 100.0 as total_value
              FROM orders o
              JOIN order_items oi ON o.id = oi.order_id
              JOIN order_item_amounts oia ON oi.id = oia.order_item_id
              WHERE o.payment_status = 'PAID'
                AND oia.type = 'RETAIL_VALUE'
                AND oi.serialized_item->'supplier'->'item_variant'->'item'->>'type' NOT IN ('affiliate', 'affiliate_with_variable_category')
            ),
            affiliate_orders AS (
              SELECT
                'Affiliate Earn' as order_type,
                COUNT(DISTINCT o.id) as order_count,
                COUNT(DISTINCT oi.id) as item_count,
                SUM(COALESCE(oia.amount_subunit, 0)) / 100.0 as total_value
              FROM orders o
              JOIN order_items oi ON o.id = oi.order_id
              JOIN order_item_amounts oia ON oi.id = oia.order_item_id
              WHERE o.payment_status = 'PAID'
                AND oia.type = 'MEMBER_PAID_ITEM'
                AND oi.serialized_item->'supplier'->'item_variant'->'item'->>'type' IN ('affiliate', 'affiliate_with_variable_category')
            )
            SELECT * FROM standard_orders UNION ALL SELECT * FROM affiliate_orders ORDER BY total_value DESC
            """
        ]
    },

    "order_analysis": {
        "description": "Analyze order patterns and performance",
        "key_tables": ["orders", "programs", "order_items", "order_item_amounts", "order_fulfillment_amounts"],
        "common_filters": [
            "orders.created_at BETWEEN dates",
            "orders.fulfillment_status IN (status_list)",
            "orders.payment_status IN (status_list)",
            "orders.program_id = specific_program"
        ],
        "sql_templates": [
            "SELECT COUNT(*) as order_count FROM orders",
            "SELECT p.name as program_name, COUNT(o.id) as order_count FROM orders o JOIN programs p ON o.program_id = p.id GROUP BY p.name",
            "SELECT fulfillment_status, COUNT(*) as count FROM orders GROUP BY fulfillment_status"
        ]
    },

    "program_analysis": {
        "description": "Program performance and comparison",
        "key_tables": ["programs", "orders", "order_items", "order_item_amounts"],
        "key_relationships": [
            "orders.program_id links to programs.id - CRITICAL for program categorization"
        ],
        "sql_templates": [
            "SELECT p.name, COUNT(o.id) as total_orders FROM programs p LEFT JOIN orders o ON p.id = o.program_id GROUP BY p.id, p.name",
            "SELECT p.name, SUM(oia.amount_subunit)/100.0 as total_revenue FROM programs p JOIN orders o ON p.id = o.program_id JOIN order_items oi ON o.id = oi.order_id JOIN order_item_amounts oia ON oi.id = oia.order_item_id WHERE oia.type = 'item_price' GROUP BY p.id, p.name"
        ]
    },

    "supplier_analysis": {
        "description": "Supplier/merchant performance analysis with CORRECT business logic",
        "key_tables": ["suppliers", "order_suppliers", "order_items", "order_item_amounts", "orders"],
        "key_relationships": [
            "order_items belong to order_suppliers",
            "order_suppliers belong to suppliers",
            "Use RETAIL_VALUE for standard orders, MEMBER_PAID_ITEM for affiliate orders"
        ],
        "sql_templates": [
            """
            -- Comprehensive supplier analysis with both order types
            WITH standard_merchant_redemptions AS (
              SELECT
                s.id as supplier_id,
                s.name as merchant_name,
                'Standard (Points Burn)' as order_type,
                SUM(COALESCE(oia.amount_subunit, 0)) / 100.0 as total_redemption_value,
                COUNT(DISTINCT o.id) as total_orders,
                COUNT(DISTINCT oi.id) as total_items
              FROM suppliers s
              INNER JOIN order_suppliers os ON os.supplier_id = s.id
              INNER JOIN order_items oi ON oi.order_supplier_id = os.id
              INNER JOIN orders o ON o.id = oi.order_id
              INNER JOIN order_item_amounts oia ON oia.order_item_id = oi.id
              WHERE s.is_active = true
                AND o.payment_status = 'PAID'
                AND oia.type = 'RETAIL_VALUE'
                AND oi.serialized_item->'supplier'->'item_variant'->'item'->>'type' NOT IN ('affiliate', 'affiliate_with_variable_category')
              GROUP BY s.id, s.name
            ),
            affiliate_merchant_redemptions AS (
              SELECT
                s.id as supplier_id,
                s.name as merchant_name,
                'Affiliate (Points Earn)' as order_type,
                SUM(COALESCE(oia.amount_subunit, 0)) / 100.0 as total_redemption_value,
                COUNT(DISTINCT o.id) as total_orders,
                COUNT(DISTINCT oi.id) as total_items
              FROM suppliers s
              INNER JOIN order_suppliers os ON os.supplier_id = s.id
              INNER JOIN order_items oi ON oi.order_supplier_id = os.id
              INNER JOIN orders o ON o.id = oi.order_id
              INNER JOIN order_item_amounts oia ON oia.order_item_id = oi.id
              WHERE s.is_active = true
                AND o.payment_status = 'PAID'
                AND oia.type = 'MEMBER_PAID_ITEM'
                AND oi.serialized_item->'supplier'->'item_variant'->'item'->>'type' IN ('affiliate', 'affiliate_with_variable_category')
              GROUP BY s.id, s.name
            )
            SELECT merchant_name, order_type, total_redemption_value, total_orders, total_items
            FROM (SELECT * FROM standard_merchant_redemptions UNION ALL SELECT * FROM affiliate_merchant_redemptions) combined
            ORDER BY total_redemption_value DESC LIMIT 15
            """
        ]
    },

    "item_analysis": {
        "description": "Item performance and categorization",
        "key_tables": ["order_items", "order_item_amounts"],
        "key_fields": [
            "order_items.serialized_item (jsonb) - contains item hierarchy data",
            "items.type (from serialized_item) - IMPORTANT for categorization"
        ],
        "sql_templates": [
            "SELECT oi.serialized_item->>'name' as item_name, COUNT(*) as order_count FROM order_items oi GROUP BY oi.serialized_item->>'name' ORDER BY order_count DESC LIMIT 10",
            "SELECT oi.serialized_item->'item_variant'->'item'->>'type' as item_type, COUNT(*) as count FROM order_items oi WHERE oi.serialized_item->'item_variant'->'item'->>'type' IS NOT NULL GROUP BY oi.serialized_item->'item_variant'->'item'->>'type'"
        ]
    },

    "financial_reporting": {
        "description": "Financial and amount analysis",
        "key_tables": ["order_item_amounts", "order_fulfillment_amounts"],
        "key_calculations": [
            "SUM(amount_subunit) for revenue calculations - amounts in subunits (divide by 100)",
            "Currency conversions using exchange_rate"
        ],
        "sql_templates": [
            "SELECT SUM(amount_subunit)/100.0 as total_revenue FROM order_item_amounts WHERE type = 'item_price' AND created_at >= CURRENT_DATE - INTERVAL '30 days'",
            "SELECT currency_code, SUM(amount_subunit)/100.0 as total FROM order_item_amounts WHERE type = 'item_price' GROUP BY currency_code",
            "SELECT DATE_TRUNC('day', created_at) as date, SUM(amount_subunit)/100.0 as daily_revenue FROM order_item_amounts WHERE type = 'item_price' GROUP BY DATE_TRUNC('day', created_at) ORDER BY date"
        ]
    }
}

# Important notes for query generation
QUERY_GUIDELINES = {
    "monetary_amounts": "All monetary amounts are stored in subunits (e.g., cents). Divide by 100 for dollar amounts.",
    "program_categorization": "Use orders.program_id to categorize orders by program - this is CRITICAL",
    "supplier_hierarchy": "order_items belong to order_suppliers, order_suppliers belong to suppliers",
    "item_data": "order_items.serialized_item contains JSON with item hierarchy: supplier -> item_variant -> item",
    "item_types": "items.type is important for categorization (gift_card, physical_product, digital, etc.)",
    "payment_status_values": "Use 'PAID' (uppercase) for payment status filtering, not 'paid'",
    "amount_types_business_logic": "CRITICAL: Use 'RETAIL_VALUE' for standard/points spend orders, 'MEMBER_PAID_ITEM' for affiliate/points earn orders",
    "json_path_structure": "CRITICAL: Use serialized_item->'supplier'->'item_variant'->'item'->>'type' (not just item_variant->item)",
    "order_type_classification": "affiliate/affiliate_with_variable_category = Affiliate Earn (use MEMBER_PAID_ITEM), others = Points Spend (use RETAIL_VALUE)",
    "timestamps": "Use appropriate timezone handling for timestamp comparisons",
    "json_columns": "Use JSON operators (->, ->>, @>, etc.) for JSONB columns like serialized_item",
    "currency_handling": "Always consider currency_code when working with monetary amounts",
    "active_records": "Most entities have is_active flags - filter appropriately",
    "external_ids": "Use external_id fields for external system integration",
    "pagination": "Consider LIMIT and OFFSET for large result sets",
    "performance": "Use indexed columns in WHERE clauses when possible",
    "correct_joins": "ALWAYS use proper JOINs: orders->programs via program_id, order_items->order_suppliers->suppliers",
    "cte_usage": "For complex analysis, use CTEs to separate standard vs affiliate order logic"
}

def get_table_info(table_name):
    """Get detailed information about a specific table"""
    return DATABASE_SCHEMA.get(table_name, {})

def get_related_tables(table_name):
    """Get tables related to the specified table"""
    related = []
    for relationship_type, relationships in SCHEMA_RELATIONSHIPS.items():
        for rel in relationships:
            if table_name in rel:
                # Extract table names from relationship string
                tables = [t.strip() for t in rel.replace('->', '').replace('(', '').replace(')', '').split()]
                related.extend([t for t in tables if t != table_name and not t.startswith('one') and not t.startswith('many')])
    return list(set(related))

def get_query_suggestions(query_type):
    """Get query pattern suggestions for common use cases"""
    return COMMON_QUERY_PATTERNS.get(query_type, {})

def get_all_tables():
    """Get list of all documented tables"""
    return list(DATABASE_SCHEMA.keys())

def format_schema_summary():
    """Format a summary of the database schema for the ReAct agent"""
    summary = "DATABASE SCHEMA SUMMARY\n"
    summary += "=" * 50 + "\n\n"

    for table_name, table_info in DATABASE_SCHEMA.items():
        summary += "TABLE: {}\n".format(table_name)
        summary += "Description: {}\n".format(table_info.get('description', 'No description'))
        summary += "Key columns: {}\n".format(len(table_info.get('columns', {})))
        summary += "Indexes: {}\n".format(len(table_info.get('indexes', [])))
        summary += "\n"

    summary += "KEY RELATIONSHIPS:\n"
    for rel_type, relationships in SCHEMA_RELATIONSHIPS.items():
        summary += "\n{}:\n".format(rel_type.replace('_', ' ').title())
        for rel in relationships:
            summary += "  - {}\n".format(rel)

    return summary
