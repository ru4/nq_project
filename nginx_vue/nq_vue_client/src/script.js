export function removeTime(date) {

    if (date instanceof Date) return `${date.getFullYear()}-${date.getMonth() + 1}-${date.getDate()}`;
    return date;

}
