create table product (name varchar(40) primary key, price int, stock int);
create table orders (id int auto_increment primary key, item varchar(40), status varchar(20));
