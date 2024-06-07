import moment from 'moment';

export function removeTime(date) {

    if (date instanceof Date) return `${date.getFullYear()}-${date.getMonth() + 1}-${date.getDate()}`;
    return date;

}

export function formate_datetime(date) {

    var a = moment(date);
    var check = a.isValid();
    if(check) return moment(date).format('YYYY-MM-DDTHH:mm:ss');
    return date;
    
    // catch
    // {
    //     const pad = (num) => num.toString().padStart(2, '0');
    //     const year = date.getFullYear();
    //     const month = pad(date.getMonth() + 1); // Months are zero-based
    //     const day = pad(date.getDate());
    //     const hours = pad(date.getHours());
    //     const minutes = pad(date.getMinutes());
        
    //     return `${year}-${month}-${day}T${hours}:${minutes}`;
    
    // }


    
  }

  export function isTauri() {
    return typeof window !== 'undefined' && window.__TAURI__ !== undefined;
  }