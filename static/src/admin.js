const app = Vue.createApp({

    delimiters: ['[[', ']]'],

    data(){
        return{
            sidebarOpen: false,
            activeMenu: "dashboard",
            totalTreks: 0,
            totalTrekkers: 0,
            totalStaffs: 0,
            totalBookings: 0,
            treks: [],
            trekkers: [],
            staffs: [],
            bookings_info: [],
        }
    },

    mounted(){
        fetch('/admin/data')
        .then(res => res.json())
        .then(data => {
            this.totalTreks = data.total_treks
            this.totalTrekkers = data.total_trekkers
            this.totalStaffs = data.total_staffs
            this.totalBookings = data.total_bookings
            this.treks = data.treks
            this.trekkers = data.trekkers
            this.staffs = data.staffs
            this.bookings_info = data.bookings_info
        });
    },

    methods: {

        toggleSideBar(){
            this.sidebarOpen = !this.sidebarOpen;
        },

        setMenu(menu){
            this.activeMenu = menu;
        },

        toggleBlacklist(status, UID){
            let send_status = null

            if (status === 1){
                send_status = 0
            }
            else{
                send_status = 1
            }

            fetch(`/admin/toggle_blacklist?status=${send_status}&id=${UID}`)
            .then(res => res.json())
            .then(data => {
                if (data.success === true) {
                    this.staffs = data.staffs
                    this.trekkers = data.trekkers
                }
            })
        },

        openTreks(UID){
            window.location.href = `/admin/assign_trek?id=${UID}`
        },

        closeTrek(TID){
            fetch(`/admin/close_trek?id=${TID}`)
            .then(res => res.json())
            .then(data => {
                if (data.success === true) {
                    this.treks = data.treks
                    this.bookings_info = data.bookings_info
                }
            })
        },
    }

})

app.mount("#app")