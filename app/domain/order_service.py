from app.db.connection import get_connection


# --------------------------------------------------
# Get order details
# --------------------------------------------------

def get_order(user_id: str, order_id: str):
    """
    Retrieve an order belonging to the authenticated user.
    """

    connection = get_connection()

    try:
        order = connection.execute(
            """
            SELECT
                o.id AS order_id,
                o.restaurant_id,
                r.name AS restaurant_name,
                o.status,
                o.total_inr,
                o.eta_mins,
                o.created_at,
                o.updated_at
            FROM orders AS o
            JOIN restaurants AS r
                ON r.id = o.restaurant_id
            WHERE o.id = ?
              AND o.user_id = ?
            """,
            (order_id, user_id),
        ).fetchone()

        if order is None:
            return None

        items = connection.execute(
            """
            SELECT
                menu_item_id,
                name_snapshot,
                quantity,
                unit_price_inr,
                quantity * unit_price_inr AS subtotal_inr
            FROM order_items
            WHERE order_id = ?
            """,
            (order_id,),
        ).fetchall()

        return {
            **dict(order),
            "items": [dict(item) for item in items],
        }

    finally:
        connection.close()

def advance_order_status(user_id: str, order_id: str):
    """
    Simulate the next stage of an order's delivery lifecycle.
    Only the order's owner can advance it.
    """

    status_flow = {
        "PLACED": "ACCEPTED",
        "ACCEPTED": "PREPARING",
        "PREPARING": "OUT_FOR_DELIVERY",
        "OUT_FOR_DELIVERY": "DELIVERED",
    }

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Find the order belonging to this user.
        order = connection.execute(
            """
            SELECT
            o.id,
            o.status,
            r.is_open
        FROM orders o
        JOIN restaurants r ON r.id = o.restaurant_id
        WHERE o.id = ? AND o.user_id = ?
            """,
            (order_id, user_id),
        ).fetchone()

        if order is None:
            raise ValueError("Order not found.")

        current_status = order["status"]

        if current_status not in status_flow:
            raise ValueError(
                f"Order cannot advance from status: {current_status}"
            )
                # A closed restaurant cannot accept a newly placed order.
        if current_status == "PLACED" and not order["is_open"]:
            raise ValueError(
                "This restaurant is closed and cannot accept the order."
            )
        next_status = status_flow[current_status]

        connection.execute(
            """
            UPDATE orders
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND user_id = ?
            """,
            (next_status, order_id, user_id),
        )

        connection.commit()

        return {
            "message": "Order status updated successfully.",
            "order_id": order_id,
            "previous_status": current_status,
            "current_status": next_status,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def cancel_order(user_id: str, order_id: str):
    """
    Cancel an order if it has not entered food preparation.
    Only the order owner can cancel it.
    """

    cancellable_statuses = {"PLACED", "ACCEPTED"}

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        order = connection.execute(
            """
            SELECT id, status
            FROM orders
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user_id),
        ).fetchone()

        if order is None:
            raise ValueError("Order not found.")

        current_status = order["status"]

        if current_status not in cancellable_statuses:
            raise ValueError(
                f"Order cannot be cancelled because its current status is {current_status}."
            )

        connection.execute(
            """
            UPDATE orders
            SET status = 'CANCELLED',
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user_id),
        )

        connection.commit()

        return {
            "message": "Order cancelled successfully.",
            "order_id": order_id,
            "previous_status": current_status,
            "current_status": "CANCELLED",
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()