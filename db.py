import mysql.connector
import json

# MYSQL CONNECTION

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="uncommon_goods"
    )
    cursor = conn.cursor()
    return conn, cursor


# ADD STATUS COLUMN TO EXISTING product_link
def add_status_column():
    conn, cursor = get_connection()
    try:
        cursor.execute("""

            SELECT COUNT(*)

            FROM information_schema.columns

            WHERE table_schema = DATABASE()

            AND table_name='product_links'

            AND column_name='status'

        """)

        exists = cursor.fetchone()[0]
        if exists == 0:
            cursor.execute("""

                ALTER TABLE product_links
                ADD COLUMN status VARCHAR(20)
                DEFAULT 'pending'
            """)
            conn.commit()
            print("status column added")
        else:
            print("status already exists")
    except Exception as e:
        print(e)
    finally:
        cursor.close()
        conn.close()


# CREATE PRODUCTS TABLE

def create_products_table():

    conn, cursor = get_connection()

    query = """

    CREATE TABLE IF NOT EXISTS products_2(

        id INT AUTO_INCREMENT PRIMARY KEY,
        item_id BIGINT,
        name TEXT,
        product_url TEXT,
        page_html LONGBLOB,
        description LONGTEXT,
        tag_line TEXT,
        size_info VARCHAR(255),
        materials JSON,
        images JSON,
        key_features JSON,
        sku BIGINT,
        color VARCHAR(255),
        price FLOAT,
        inventory INT,
        number_sold INT,
        variant_url TEXT,
        review_summary JSON,
        reviews JSON
    )

    """
    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()

# INSERT URLS

def insert_urls(urls):

    conn, cursor = get_connection()
    query = """

    INSERT IGNORE INTO product_links(

        url,
        status
    )
    VALUES( %s,'pending')

    """
    data = [(url,) for url in urls]

    cursor.executemany( query, data)
    conn.commit()
    print(cursor.rowcount, "inserted")
    cursor.close()
    conn.close()

# FETCH ONLY PENDING URLS

def fetch_product_urls():

    conn, cursor = get_connection()

    query = """
    SELECT url FROM product_links WHERE status='pending'
    """
    cursor.execute( query,)
    urls = [
        row[0]
        for row in cursor.fetchall()
    ]
    cursor.close()
    conn.close()
    return urls

# MARK URL DONE

def mark_product_url_done(url):
    conn, cursor = get_connection()
    try:

        query = """

         UPDATE product_links SET status='done' WHERE url=%s

        """

        cursor.execute( query, (url,) )
        conn.commit()

    except Exception as e:
        print("update failed:", e )
    finally:

        cursor.close()
        conn.close()

# INSERT PRODUCT

def insert_product(data):

    conn, cursor = get_connection()

    try:

        product = data.get("product")
        variants = data.get("variants" )
        reviews_payload = data.get("reviews")
        review_summary = reviews_payload.get("product")
        reviews = reviews_payload.get("reviews",[])

        query = """

        INSERT INTO products_2(

            item_id,
            name,
            product_url,
            page_html,
            description,
            tag_line,
            size_info,
            materials,
            images,
            key_features,

            sku,
            color,
            price,
            inventory,
            number_sold,
            variant_url,

            review_summary,
            reviews

        )

        VALUES(

            %s,%s,%s,%s,
            %s,%s,%s,
            %s,%s,%s,

            %s,%s,%s,
            %s,%s,%s,

            %s,%s
        )

        """

        for variant in variants:


            values = (

                product.get("item_id"),
                product.get("name"),
                product.get("product_url"),
                data.get("page_html"),
                product.get("description"),
                product.get("tag_line"),
                product.get("size_info"),
                json.dumps(product.get("materials",[])),
                json.dumps(product.get( "images",[])),
                json.dumps(product.get("key_features",[] )),
                variant.get("sku"),
                variant.get("color"),
                variant.get("price"),
                variant.get("inventory"),
                variant.get("number_sold"),
                variant.get("variant_url"),
                json.dumps(review_summary),
                json.dumps(reviews)
            )

            cursor.execute(query,values)

        conn.commit()

        print("Inserted:",product["item_id"])
    except Exception as e:
        print("Insert failed:", e)
        
        conn.rollback()

    finally:

        cursor.close()
        conn.close()