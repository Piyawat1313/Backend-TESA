package main

import (
	"context"
	"database/sql"
	"log"
	"time"
)

func getAllDatas() ([]Alldata, error) {
	// set time
	ctx, cancle := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancle()
	results, err := Db.QueryContext(ctx, `SELECT
	id,
	Fname,
	Lname,
	tel
	FROM Alldata`)

	if err != nil {
		log.Print(err.Error())
		return nil, err
	}

	defer results.Close()
	Alldatas := make([]Alldata, 0)
	for results.Next() {
		var ad Alldata
		results.Scan(&ad.Id, &ad.Fname, &ad.Lname, &ad.Tel)

		Alldatas = append(Alldatas, ad)
	}
	return Alldatas, nil

}

func getAllData(adsID int) (*Alldata, error) {
	ctx, cancle := context.WithTimeout(context.Background(), 3*time.Second)

	defer cancle()
	row := Db.QueryRowContext(ctx, `SELECT
	id,
	Fname,
	Lname,
	tel
	FROM Alldata
	WHERE id = ?`, adsID)

	alldatass := &Alldata{}
	err := row.Scan(
		&alldatass.Id,
		&alldatass.Fname,
		&alldatass.Lname,
		&alldatass.Tel,
	)

	if err == sql.ErrNoRows {
		return nil, nil
	} else if err != nil {
		log.Println(err)
		return nil, err
	}
	return alldatass, err
}
