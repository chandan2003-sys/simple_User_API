# from fastapi import APIRouter, HTTPException
# from app.models import Item
# from app.database import item_collection
# from app.redis_client import redis_client
# from fastapi import Query

# router = APIRouter()

# # CREATE ITEM (MongoDB)
# @router.post("/items", status_code=201)
# def create_item(item: Item):
#     if item_collection.find_one({"item_id": item.item_id}):
#         raise HTTPException(status_code=409, detail="Item already exists")

#     item_collection.insert_one(item.dict())
#     return {"message": "Item created successfully"}

# # READ ITEM (MongoDB + Redis counter)
# @router.get("/items/{item_id}")
# def get_item(item_id: int):
#     item = item_collection.find_one(
#         {"item_id": item_id},
#         {"_id": 0}
#     )

#     if not item:
#         raise HTTPException(status_code=404, detail="Item not found")

#     # Increment API hit count in Redis
#     redis_key = f"item:{item_id}:count"
#     count = redis_client.incr(redis_key)

#     return {
#         "item": item,
#         "api_hit_count": count
#     }

# # READ ALL ITEMS
# @router.get("/items")
# def get_all_items():
#     return list(item_collection.find({}, {"_id": 0}))

# # UPDATE ITEM
# @router.put("/items/{item_id}")
# def update_item(item_id: int, item: Item):
#     result = item_collection.update_one(
#         {"item_id": item_id},
#         {"$set": item.dict()}
#     )

#     if result.matched_count == 0:
#         raise HTTPException(status_code=404, detail="Item not found")

#     return {"message": "Item updated"}
# @router.post("/items/{item_id}/expire")
# def set_item_counter_expiry(
#     item_id: int,
#     ttl_seconds: int = Query(..., gt=0)
# ):
#     redis_key = f"item:{item_id}:count"

#     # Check if key exists
#     if not redis_client.exists(redis_key):
#         raise HTTPException(
#             status_code=404,
#             detail="Redis counter does not exist for this item"
#         )

#     redis_client.expire(redis_key, ttl_seconds)

#     return {
#         "message": "Expiry time set successfully",
#         "item_id": item_id,
#         "expires_in_seconds": ttl_seconds
#     }

# # DELETE ITEM
# @router.delete("/items/{item_id}")
# def delete_item(item_id: int):
#     result = item_collection.delete_one({"item_id": item_id})

#     if result.deleted_count == 0:
#         raise HTTPException(status_code=404, detail="Item not found")

#     # Remove counter from Redis
#     redis_client.delete(f"item:{item_id}:count")

#     return {
#         "message": "Item deleted successfully",
#         "item_id": item_id
#     }



from fastapi import APIRouter, HTTPException, Query
from app.models import ItemCreate, ItemUpdate
from app.database import item_collection
from app.redis_client import redis_client

router = APIRouter()

# ----------1------ CREATE ----------------
@router.post("/items", status_code=201)
def create_item(item: ItemCreate):
    if item_collection.find_one({"item_id": item.item_id}):
        raise HTTPException(
            status_code=409,
            detail="Item ID already exists"
        )

    item_collection.insert_one(item.dict())
    return {"message": "Item created successfully"}

# ---------------- READ ONE ----------------
@router.get("/items/{item_id}")
def get_item(item_id: int):
    item = item_collection.find_one(
        {"item_id": item_id},
        {"_id": 0}
    )

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    # Redis hit counter
    redis_key = f"item:{item_id}:count"
    count = redis_client.incr(redis_key)

    return {
        "item": item,
        "api_hit_count": count
    }

# ---------------- READ ALL ----------------
@router.get("/items")
def get_all_items():
    return list(item_collection.find({}, {"_id": 0}))

# ---------------- UPDATE ----------------
@router.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate):
    result = item_collection.update_one(
        {"item_id": item_id},
        {"$set": item.dict()}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")

    return {"message": "Item updated successfully"}


# ---------------- SET REDIS EXPIRY ----------------
@router.post("/items/{item_id}/expire")
def set_item_counter_expiry(
    item_id: int,
    ttl_seconds: int = Query(..., gt=0)
):
    redis_key = f"item:{item_id}:count"

    if not redis_client.exists(redis_key):
        raise HTTPException(
            status_code=404,
            detail="Redis counter does not exist for this item"
        )

    redis_client.expire(redis_key, ttl_seconds)

    return {
        "message": "Expiry set successfully",
        "item_id": item_id,
        "expires_in_seconds": ttl_seconds
    }

# ---------------- DELETE ----------------
@router.delete("/items/{item_id}", status_code=200)
def delete_item(item_id: int):
    result = item_collection.delete_one({"item_id": item_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")

    redis_client.delete(f"item:{item_id}:count")

    return {
        "message": "Item deleted successfully",
        "item_id": item_id
    }
