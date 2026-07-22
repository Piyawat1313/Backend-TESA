package main

import (
	"context"
	"log"
	"time"
)

func insertProduct(alldatas Alldata) (int, error) {
	ctx, cancle := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancle()

	results, err := Db.ExecContext(ctx, `INSERT INTO Alldata(
	id,
	Fname,
	Lname,
	tel) VALUES (?, ?, ?, ?)`,
		alldatas.Id,
		alldatas.Fname,
		alldatas.Lname,
		alldatas.Tel)

	if err != nil {
		log.Println(err.Error())
		return 0, err
	}

	insertID, err := results.LastInsertId()

	if err != nil {
		log.Println(err.Error())
		return 0, err
	}

	return int(insertID), nil
}
