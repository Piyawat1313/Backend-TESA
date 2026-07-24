package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"strconv"
	"strings"
)

func handleAlldatas(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodGet:
		AlldataList, err := getAllDatas()
		if err != nil {
			w.WriteHeader(http.StatusInternalServerError)
			return
		}
		// แปลงเป็น Json
		j, err := json.Marshal(AlldataList)

		if err != nil {
			log.Println(err)
		}

		_, err = w.Write(j)
		if err != nil {
			log.Println(err)
		}

	case http.MethodPost:
		var ads Alldata
		err := json.NewDecoder(r.Body).Decode(&ads)

		if err != nil {
			log.Print(err)
			w.WriteHeader(http.StatusBadRequest)
			return
		}
		adsID, err := insertProduct(ads)

		if err != nil {
			log.Print(err)
			w.WriteHeader(http.StatusBadRequest)
			return
		}
		w.WriteHeader(http.StatusCreated)
		w.Write([]byte(fmt.Sprintf(`{"allDataID":%d}`, adsID)))

	case http.MethodOptions:
		return

	default:
		w.WriteHeader(http.StatusMethodNotAllowed)

	}
}

func handleAlldata(w http.ResponseWriter, r *http.Request) {
	urlPathSegments := strings.Split(r.URL.Path, fmt.Sprintf("%s/", allDataPath))

	if len(urlPathSegments[1:]) > 1 {
		w.WriteHeader(http.StatusBadRequest)
		return
	}

	adsID, err := strconv.Atoi(urlPathSegments[len(urlPathSegments)-1])

	if err != nil {
		log.Println(err)
		w.WriteHeader(http.StatusNotFound)
		return
	}

	switch r.Method {
	case http.MethodGet:
		AlldataList, err := getAllData(adsID)
		if err != nil {
			w.WriteHeader(http.StatusInternalServerError)
			return
		}

		if AlldataList == nil {
			w.WriteHeader(http.StatusNotFound)
			return
		}

		// แปลงเป็น Json
		j, err := json.Marshal(AlldataList)

		if err != nil {
			log.Print(err)
			w.WriteHeader(http.StatusBadRequest)
			return
		}

		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)

		_, err = w.Write(j)
		if err != nil {
			log.Fatal(err)
		}

	default:
		w.WriteHeader(http.StatusMethodNotAllowed)
	}

}
