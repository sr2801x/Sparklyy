from fastapi import FastAPI,HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import create_engine, text



app=FastAPI()
@app.get("/")
def home():
    return {"message":"welcome to product inventory"}
products=[]
class ProductCreate(BaseModel):
    name:str
    category:str
    price:int
    stock:int
class ProductUpdate(BaseModel):
    name:Optional[str]=None
    category:Optional[str]=None
    price:Optional[int]=None
    stock:Optional[int]=None

@app.get("/products")
def get_products(category:Optional[str]=None):
    if category is None:
        return {"products":products}
    result=[]
    for product in products:
        if product["category"]==category:
            result.append(product)
    return {"products":result}        
#get by id
@app.get("/products/{product_id}")
def get_products_byid(product_id:int):
    for product in products:    
        if product["id"]==product_id:
            return product
    raise HTTPException(status_code=404,detail="Product not found")

    
#get by category
# @app.get("/products/{product_category}") route conflict hoga is se(path parameter vs path parameter)kuki hmne already products/product_id vala bana diya h 
# def get_products_by_category(product_category:str):agr mai http://127.0.0.1:8000/products/electronic url bhejungi vo confuse hoga or electronic ko int banane ki koshish krega
#     for product in products:
#         if product["category"]==product_category:
#             return product
@app.post("/products", status_code=201)

def create_products(product:ProductCreate):
    if products:
        new_id=products[-1]["id"]+1#we can not do len(products)+1 for new_id as if i delete some id in btw then the whole logic is of no point
    else:
        new_id=1
    new_product={"id":new_id,"name":product.name,"category":product.category,"price":product.price,"stock":product.stock}
    products.append(new_product)
    return new_product

@app.put("/products/{product_id}")

def update_product(product_id:int, update_product:ProductCreate):#isme hm productupdaet nhi use kr skte kuki vo optional values k liye bnaya h hmne agr user isme kuch ni dalega ya none dalega to bhi server acdcept krlega jb ki for product inventory hme sari feilds required h jeseki price usme none accept nhi kr sktye
    for product in products:
        if product["id"]==product_id:
            product["name"]=update_product.name
            product["category"]=update_product.category
            product["price"]=update_product.price
            product["stock"]=update_product.stock
            return product
    raise HTTPException(status_code=404,detail="product not found") 

@app.patch("/products/{product_id}")

def update_product_by_feild(product_id:int,update_product:ProductUpdate):#idhr hme productUpdate use krna pdega kuki fir sari field s imp hojegi or 
    for product in products:
        if product["id"]==product_id:
            if update_product.name is not None:
                product["name"]=update_product.name
            if update_product.category is not None:
                product["category"]=update_product.category
            if update_product.price is not None:
                product["price"]=update_product.price
            if update_product.stock is not None:
                product["stock"]=update_product.stock 
            return product         
    raise HTTPException(status_code=404,detail="product does not exist")    


@app.delete("/products/{product_id}",status_code=204)

def delete_products(product_id:int):
    for product in products:
        if product["id"]==product_id:
            products.remove(product)
            return
    raise HTTPException(status_code=404, detail="product doesnt exist")    
