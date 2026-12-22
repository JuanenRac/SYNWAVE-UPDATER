// =============================================================================
// SYNWAVE-UPDATER - Qt Quick visual desktop shell: Main.qml
// Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
// GPL-3.0-or-later - see LICENSE
// =============================================================================
// A real QML control surface over qt_gui.py's manifest/update bridge.  No
// project row, metric or operation result is hard-coded here: the Python
// backend supplies actual discovery and update data to this presentation.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import QtQuick.VectorImage

ApplicationWindow {
    id: window
    width: 1500
    height: 900
    minimumWidth: 1280
    minimumHeight: 680
    visible: true
    visibility: Window.Maximized
    title: "SYNWAVE Updater"
    color: "#0B0B0D"

    property string languageTick: backend.language
    property color canvasColor: "#0B0B0D"
    property color panel: "#16171A"
    property color panelAlt: "#202227"
    property color border: "#3A3E45"
    property color textPrimary: "#FFFFFF"
    property color textMuted: "#9BA1A8"
    property color cyan: "#FF2A3C"
    property color blue: "#FF2A3C"
    property color green: "#D8DDE4"
    property color amber: "#FF8A94"
    property color red: "#FF2A3C"

    function ui(key) {
        // Keeping this dependency makes all bound labels refresh when the
        // language changes, without a duplicated QML translation catalogue.
        var ignored = languageTick
        return backend.text(key)
    }

    function stateColor(stateKey) {
        if (stateKey === "state_outdated") return red
        if (stateKey === "state_up_to_date") return green
        if (stateKey === "state_not_installed") return textMuted
        if (stateKey === "state_ahead") return amber
        return cyan
    }

    function checkpointColor(state) {
        if (state === "done") return green
        if (state === "active") return cyan
        if (state === "failed") return red
        if (state === "skipped") return textMuted
        return border
    }

    component LabelText: Text {
        color: window.textPrimary
        // Bahnschrift gives Windows the intended angular/technical character;
        // Qt falls back cleanly to the system sans family on Linux/server computer.
        font.family: "Bahnschrift"
        font.pixelSize: 12
        renderType: Text.QtRendering
    }

    component SectionPanel: Rectangle {
        color: window.panel
        radius: 16
        border.width: 1
        border.color: window.border
    }

    component MetricCard: Rectangle {
        id: metric
        required property string caption
        required property string value
        required property color accent
        color: window.panelAlt
        radius: 11
        height: 72
        border.width: 1
        border.color: Qt.rgba(accent.r, accent.g, accent.b, 0.35)
        Row {
            anchors.fill: parent
            anchors.margins: 12
            spacing: 10
            Rectangle { width: 4; height: parent.height; radius: 2; color: metric.accent }
            Column {
                anchors.verticalCenter: parent.verticalCenter
                spacing: 2
                LabelText { text: metric.value; color: metric.accent; font.pixelSize: 22; font.bold: true }
                LabelText { text: metric.caption; color: window.textMuted; font.pixelSize: 11 }
            }
        }
    }

    // Qt Controls use the platform style by default, which can mean dark
    // text over our dark background. These components own every colour and
    // font used by interactive controls so the visual language is stable on
    // Windows, Linux and a future server computer desktop session.
    component GameButton: Button {
        id: gameButton
        property color accent: window.blue
        implicitHeight: 42
        hoverEnabled: true
        font.family: "Bahnschrift"
        font.pixelSize: 12
        font.bold: true
        contentItem: Text {
            text: gameButton.text
            color: gameButton.enabled ? "#FFFFFF" : "#5E656E"
            font: gameButton.font
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 10
            border.width: 1
            border.color: gameButton.enabled ? Qt.lighter(gameButton.accent, gameButton.hovered ? 1.28 : 1.08) : "#202227"
            color: !gameButton.enabled ? "#16171A" : (gameButton.down ? Qt.darker(gameButton.accent, 1.38) : (gameButton.hovered ? Qt.lighter(gameButton.accent, 1.14) : gameButton.accent))
            Behavior on color { ColorAnimation { duration: 130 } }
            Rectangle { anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top; height: 1; radius: 1; color: gameButton.enabled ? "#D8DDE4" : "#3A3E45"; opacity: 0.55 }
        }
    }

    // A real Version/Author/Email/License info row, matching
    // SYNWAVE-STUDIO's own About.tsx InfoRow.
    component AboutInfoRow: Rectangle {
        property string label: ""
        property string value: ""
        property color valueColor: window.textPrimary
        Layout.fillWidth: true
        implicitHeight: 34
        radius: 8
        color: "#0B0B0D"
        border.width: 1
        border.color: window.border
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 12
            LabelText { text: label.toUpperCase(); color: window.textMuted; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1 }
            Item { Layout.fillWidth: true }
            LabelText { text: value; color: valueColor; font.pixelSize: 11 }
        }
    }

    component ColumnHeader: LabelText {
        color: window.textMuted; font.pixelSize: 10; font.bold: true; elide: Text.ElideRight; horizontalAlignment: Text.AlignHCenter
    }

    component GameCombo: ComboBox {
        id: gameCombo
        implicitHeight: 40
        font.family: "Bahnschrift"
        font.pixelSize: 12
        contentItem: Text {
            leftPadding: 13
            rightPadding: 34
            text: gameCombo.displayText
            color: "#FFFFFF"
            font: gameCombo.font
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        indicator: Text {
            x: gameCombo.width - width - 13
            y: (gameCombo.height - height) / 2 - 1
            text: "⌄"
            color: window.cyan
            font.family: "Bahnschrift"
            font.pixelSize: 20
        }
        background: Rectangle {
            radius: 10
            color: gameCombo.pressed ? "#202227" : (gameCombo.hovered ? "#202227" : "#202227")
            border.width: 1
            border.color: gameCombo.hovered ? "#FF2A3C" : "#3A3E45"
            Behavior on color { ColorAnimation { duration: 120 } }
        }
        delegate: ItemDelegate {
            width: gameCombo.width
            height: 39
            contentItem: Text {
                text: modelData.label || modelData
                color: "#FFFFFF"
                font.family: "Bahnschrift"
                font.pixelSize: 12
                verticalAlignment: Text.AlignVCenter
                leftPadding: 13
            }
            background: Rectangle { color: highlighted ? "#94000C" : "#202227" }
        }
        popup: Popup {
            y: gameCombo.height + 5
            width: gameCombo.width
            implicitHeight: contentItem.implicitHeight
            padding: 1
            contentItem: ListView {
                clip: true
                implicitHeight: contentHeight
                model: gameCombo.popup.visible ? gameCombo.delegateModel : null
                currentIndex: gameCombo.highlightedIndex
            }
            background: Rectangle { radius: 10; color: "#202227"; border.width: 1; border.color: "#FF2A3C" }
        }
    }

    component GameCheck: CheckBox {
        id: gameCheck
        implicitHeight: 30
        hoverEnabled: true
        indicator: Rectangle {
            implicitWidth: 19
            implicitHeight: 19
            x: gameCheck.leftPadding
            y: parent.height / 2 - height / 2
            radius: 5
            color: gameCheck.checked ? window.cyan : "#202227"
            border.width: 1
            border.color: gameCheck.hovered ? "#9BA1A8" : "#5E656E"
            Text { anchors.centerIn: parent; text: gameCheck.checked ? "✓" : ""; color: "#0B0B0D"; font.pixelSize: 15; font.bold: true }
        }
        contentItem: Text {
            text: gameCheck.text
            color: gameCheck.enabled ? window.textMuted : "#5E656E"
            font.family: "Bahnschrift"
            font.pixelSize: 11
            leftPadding: gameCheck.indicator.width + 10
            verticalAlignment: Text.AlignVCenter
            wrapMode: Text.WordWrap
        }
    }

    FolderDialog {
        id: workspaceDialog
        title: ui("workspace_caption")
        onAccepted: backend.setWorkspaceUrl(selectedFolder.toString())
    }

    Dialog {
        id: confirmDialog
        modal: true
        anchors.centerIn: parent
        width: 430
        padding: 22
        property string action: "update"
        property bool batch: false
        background: Rectangle { color: window.panel; radius: 16; border.color: window.border; border.width: 1 }
        contentItem: ColumnLayout {
            spacing: 14
            LabelText { text: confirmDialog.action === "restore" ? ui("restore_button") : (confirmDialog.action === "clean" ? ui("clean_copies_button") : (confirmDialog.batch ? ui("confirm_batch_title") : ui("confirm_action_title"))); font.pixelSize: 18; font.bold: true }
            LabelText {
                text: {
                    if (confirmDialog.action === "restore") return ui("msg_confirm_restore").replace("{name}", backend.selectedProject)
                    if (confirmDialog.action === "clean") return ui("msg_confirm_clean").replace("{name}", backend.selectedProject)
                    if (!confirmDialog.batch) return ui("confirm_action_body").replace("{project}", backend.selectedProject)
                    var count = confirmDialog.action === "install" ? backend.missingCount : backend.updateCount
                    var key = confirmDialog.action === "install" ? "confirm_batch_install_body" : "confirm_batch_update_body"
                    return ui(key).replace("{count}", String(count))
                }
                color: window.textMuted; wrapMode: Text.WordWrap; Layout.fillWidth: true
            }
            RowLayout {
                Layout.fillWidth: true
                Item { Layout.fillWidth: true }
                GameButton { text: ui("confirm_cancel_button"); accent: "#3A3E45"; onClicked: confirmDialog.close() }
                GameButton {
                    text: confirmDialog.action === "install" ? ui("install_button") : (confirmDialog.action === "restore" ? ui("restore_button") : (confirmDialog.action === "clean" ? ui("clean_copies_button") : ui("update_button")))
                    onClicked: {
                        if (confirmDialog.action === "restore") backend.restoreSelected()
                        else if (confirmDialog.action === "clean") backend.cleanSelectedBackups()
                        else if (confirmDialog.batch) backend.performBatch(confirmDialog.action, skipBuild.checked)
                        else backend.performSelected(confirmDialog.action, skipBuild.checked)
                        confirmDialog.close()
                    }
                }
            }
        }
    }

    Dialog {
        id: aboutDialog
        modal: true
        anchors.centerIn: parent
        width: 440
        padding: 24
        background: Rectangle { color: window.panel; radius: 16; border.color: window.border; border.width: 1 }
        contentItem: ColumnLayout {
            spacing: 8

            // Real animated mark, same source and renderer as the main
            // header above - not a placeholder "H" box.
            RowLayout {
                Layout.fillWidth: true
                Item { Layout.fillWidth: true }
                Rectangle {
                    Layout.preferredWidth: 88; Layout.preferredHeight: 88; radius: 20
                    color: "#202227"; border.width: 1; border.color: "#94000C"
                    VectorImage {
                        anchors.fill: parent; anchors.margins: 10
                        source: "../assets/SYNWAVE_ICON.svg"
                        preferredRendererType: VectorImage.CurveRenderer
                        animations.loops: Animation.Infinite
                        animations.paused: false
                    }
                }
                Item { Layout.fillWidth: true }
            }

            LabelText {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                text: "SYNWAVE <font color=\"" + window.cyan + "\">UPDATER</font>"
                textFormat: Text.RichText
                font.pixelSize: 20
                font.bold: true
                font.letterSpacing: 1
            }
            LabelText {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                text: ui("about_tagline")
                color: window.cyan
                font.pixelSize: 12
                font.bold: true
            }
            LabelText {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                text: ui("about_description")
                color: window.textMuted
                font.pixelSize: 11
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.topMargin: 6
                spacing: 4
                AboutInfoRow { label: ui("about_version_label"); value: backend.appVersion }
                AboutInfoRow { label: ui("about_author_label"); value: "JuanenRac (Electro Hobby 3D)" }
                AboutInfoRow {
                    label: ui("about_email_label")
                    valueColor: window.cyan
                    value: "electrohobby3d@gmail.com"
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: Qt.openUrlExternally("mailto:electrohobby3d@gmail.com") }
                }
                AboutInfoRow { label: ui("about_license_label"); value: ui("about_license") }
            }

            RowLayout { Layout.fillWidth: true; Layout.topMargin: 8
                GameButton { text: ui("open_github_button"); Layout.preferredWidth: 230; accent: "#94000C"; onClicked: Qt.openUrlExternally("https://github.com/JuanenRac/SYNWAVE-UPDATER") }
                Item { Layout.fillWidth: true }
                GameButton { text: ui("about_close_button"); Layout.preferredWidth: 152; accent: window.cyan; onClicked: aboutDialog.close() }
            }
        }
    }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#16171A" }
            GradientStop { position: 0.46; color: "#0B0B0D" }
            GradientStop { position: 1.0; color: "#0B0B0D" }
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        anchors.topMargin: 22
        anchors.bottomMargin: 18
        spacing: 16

        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 78
            spacing: 16
            Rectangle {
                width: 54; height: 54; radius: 16
                color: "#202227"; border.width: 1; border.color: "#94000C"
                // Image rasterizes SVG into one image for this surface.
                // VectorImage preserves the official SVG's supported SMIL
                // transform animation, so the mark remains alive instead
                // of becoming a static logo in the Updater command header.
                VectorImage {
                    anchors.fill: parent
                    anchors.margins: 5
                    source: "../assets/SYNWAVE_ICON.svg"
                    preferredRendererType: VectorImage.CurveRenderer
                    animations.loops: Animation.Infinite
                    animations.paused: false
                }
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 1
                LabelText { text: "SYNWAVE"; color: window.cyan; font.pixelSize: 13; font.bold: true; font.letterSpacing: 1.2 }
                LabelText { text: "UPDATER"; font.pixelSize: 27; font.bold: true; font.letterSpacing: 1.1 }
                LabelText { text: ui("ui_subtitle"); color: window.textMuted; font.pixelSize: 13 }
            }
            Rectangle {
                color: "#202227"; radius: 13; border.color: "#94000C"; border.width: 1
                Layout.preferredWidth: 225; Layout.preferredHeight: 48
                Row { anchors.centerIn: parent; spacing: 9
                    Rectangle { width: 9; height: 9; radius: 5; color: backend.busy ? window.amber : window.green
                        SequentialAnimation on opacity {
                            running: backend.busy
                            loops: Animation.Infinite
                            NumberAnimation { to: 0.32; duration: 620 }
                            NumberAnimation { to: 1; duration: 620 }
                        }
                    }
                    LabelText { text: backend.busy ? ui("status_busy") : ui("status_online"); color: window.textMuted; font.pixelSize: 11; font.bold: true }
                }
            }
            GameButton { text: ui("menu_about"); Layout.preferredWidth: 152; accent: "#94000C"; Layout.alignment: Qt.AlignRight; onClicked: aboutDialog.open() }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 45
            spacing: 10
            LabelText { text: ui("show_label"); color: window.textMuted; font.pixelSize: 12 }
            GameCombo {
                id: deployCombo; objectName: "deployCombo"
                Layout.preferredWidth: 230
                Layout.minimumWidth: 160
                Layout.fillWidth: true
                Layout.maximumWidth: 230
                model: backend.deployOptions
                textRole: "label"
                // A new list (language, refresh) puts a ComboBox back on its first entry, so the active filter is set again.
                onModelChanged: currentIndex = backend.deployIndex
                Component.onCompleted: currentIndex = backend.deployIndex
                onActivated: backend.setDeploy(backend.deployOptions[currentIndex].key)
            }
            GameCheck { id: offlineCheck; text: ui("offline_checkbox") }
            LabelText { text: ui("profile_label"); color: window.textMuted; font.pixelSize: 12 }
            GameCombo {
                id: profileCombo; objectName: "profileCombo"
                Layout.preferredWidth: 230
                Layout.minimumWidth: 160
                Layout.fillWidth: true
                Layout.maximumWidth: 230
                model: backend.profileOptions
                textRole: "label"
                function showActive() {
                    for (var i = 0; i < model.length; ++i) if (model[i].id === backend.profileId) currentIndex = i
                }
                onModelChanged: showActive()
                Component.onCompleted: showActive()
                onActivated: backend.setProfile(model[currentIndex].id)
            }
            GameCheck {
                id: signedTagsCheck
                text: ui("signed_tags_checkbox")
                checked: backend.signedTagsOnly
                onToggled: backend.setSignedTagsOnly(checked)
                ToolTip.visible: hovered; ToolTip.text: ui("signed_tags_hint")
            }
            Item { Layout.fillWidth: true }
            LabelText { text: ui("lang_label"); color: window.textMuted; font.pixelSize: 12 }
            GameCombo {
                id: languageCombo
                Layout.preferredWidth: 145
                model: [
                    { code: "en", label: "English" }, { code: "es", label: "Español" },
                    { code: "fr", label: "Français" }, { code: "it", label: "Italiano" },
                    { code: "de", label: "Deutsch" }, { code: "zh", label: "简体中文" },
                    { code: "ja", label: "日本語" }, { code: "pt", label: "Português" }
                ]
                textRole: "label"
                Component.onCompleted: {
                    for (var i = 0; i < model.length; ++i) if (model[i].code === backend.language) currentIndex = i
                }
                onActivated: backend.setLanguage(model[currentIndex].code)
            }
            GameButton { text: ui("refresh_button"); Layout.preferredWidth: 150; enabled: !backend.busy; accent: window.cyan; onClicked: backend.refresh(offlineCheck.checked) }
        }

        LabelText {
            visible: backend.profileSummary !== ""
            Layout.fillWidth: true
            Layout.preferredHeight: visible ? implicitHeight : 0
            text: backend.profileSummary; color: window.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14

            SectionPanel {
                Layout.preferredWidth: Math.max(205, Math.min(275, window.width * 0.16))
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent; anchors.margins: 18; spacing: 12
                    LabelText { text: ui("local_ecosystem_title"); font.pixelSize: 18; font.bold: true }
                    LabelText { text: ui("workspace_caption"); color: window.textMuted; font.pixelSize: 11; font.bold: true; font.letterSpacing: 1 }
                    LabelText { text: backend.workspaceRoot; color: window.textPrimary; font.pixelSize: 11; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true }
                    GameButton { text: ui("browse_button"); Layout.fillWidth: true; accent: "#94000C"; onClicked: workspaceDialog.open() }
                    Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: window.border }
                    MetricCard { Layout.fillWidth: true; caption: ui("metric_detected"); value: String(backend.discoveredCount); accent: window.cyan }
                    MetricCard { Layout.fillWidth: true; caption: ui("metric_installed"); value: String(backend.installedCount); accent: window.green }
                    MetricCard { Layout.fillWidth: true; caption: ui("metric_updates"); value: String(backend.updateCount); accent: window.amber }
                    Item { Layout.fillHeight: true }
                    LabelText { text: ui("local_footer"); color: window.textMuted; wrapMode: Text.WordWrap; font.pixelSize: 11; Layout.fillWidth: true }
                }
            }

            SectionPanel {
                id: registryPanel
                // Header and rows use the same widths. The name keeps its room: in a narrow panel the less needed columns are left out.
                readonly property bool showMaturity: width >= 640
                readonly property bool showStack: width >= 540
                readonly property int stateWidth: width >= 500 ? 132 : 92
                Layout.fillWidth: true
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent; anchors.margins: 18; spacing: 10
                    RowLayout { Layout.fillWidth: true
                        LabelText { text: ui("registry_title"); font.pixelSize: 18; font.bold: true; Layout.fillWidth: true }
                        LabelText { text: String(backend.discoveredCount) + " " + ui("metric_detected"); color: window.cyan; font.pixelSize: 11 }
                    }
                    LabelText { text: ui("registry_hint"); color: window.textMuted; font.pixelSize: 11; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                    Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 31; color: "#202227"; radius: 7
                        RowLayout { anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 18; spacing: 8
                            ColumnHeader { text: ui("col_project"); Layout.fillWidth: true; Layout.minimumWidth: 160; Layout.preferredWidth: 160; horizontalAlignment: Text.AlignLeft }
                            ColumnHeader { text: ui("col_maturity"); visible: registryPanel.showMaturity; Layout.preferredWidth: 72; Layout.maximumWidth: 72 }
                            ColumnHeader { text: ui("col_stack"); visible: registryPanel.showStack; Layout.preferredWidth: 78; Layout.maximumWidth: 78 }
                            ColumnHeader { text: ui("col_local"); Layout.preferredWidth: 46; Layout.maximumWidth: 46 }
                            ColumnHeader { text: ui("col_github"); Layout.preferredWidth: 48; Layout.maximumWidth: 48 }
                            ColumnHeader { text: ui("col_state"); Layout.preferredWidth: registryPanel.stateWidth; Layout.maximumWidth: registryPanel.stateWidth; horizontalAlignment: Text.AlignLeft }
                        }
                    }
                    ListView {
                        id: projectList
                        Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 4
                        model: backend.projects
                        ScrollBar.vertical: ScrollBar { }
                        delegate: Rectangle {
                            required property var modelData
                            property var project: modelData
                            width: projectList.width; height: 52; radius: 8
                            color: project.name === backend.selectedProject ? "#94000C" : (rowArea.containsMouse ? "#202227" : "#202227")
                            border.width: project.name === backend.selectedProject ? 1 : 0
                            border.color: "#FF2A3C"
                            Behavior on color { ColorAnimation { duration: 130 } }
                            MouseArea { id: rowArea; anchors.fill: parent; hoverEnabled: true; onClicked: backend.selectProject(project.name) }
                            RowLayout { anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 18; spacing: 8
                                Rectangle {
                                    visible: backend.profileId !== ""
                                    Layout.preferredWidth: visible ? 18 : 0; Layout.preferredHeight: 18; radius: 5
                                    color: project.inProfile ? window.cyan : "#202227"; border.width: 1; border.color: window.border
                                    Text { anchors.centerIn: parent; text: project.inProfile ? "✓" : ""; color: "#0B0B0D"; font.pixelSize: 12; font.bold: true }
                                    MouseArea { anchors.fill: parent; onClicked: backend.toggleProfileComponent(project.name); ToolTip.visible: containsMouse; ToolTip.text: ui("profile_member_tip"); hoverEnabled: true }
                                }
                                LabelText { text: (project.isChild ? "↳  " : "◆  ") + project.name; color: project.isChild ? window.textMuted : window.textPrimary; font.pixelSize: 11; Layout.fillWidth: true; Layout.minimumWidth: 160; Layout.preferredWidth: 160; elide: Text.ElideRight }
                                LabelText { text: project.maturity; color: window.textMuted; font.pixelSize: 10; visible: registryPanel.showMaturity; Layout.preferredWidth: 72; Layout.maximumWidth: 72; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight }
                                LabelText { text: project.stack; color: window.textMuted; font.pixelSize: 10; visible: registryPanel.showStack; Layout.preferredWidth: 78; Layout.maximumWidth: 78; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight }
                                LabelText { text: project.local; color: window.textMuted; font.pixelSize: 10; Layout.preferredWidth: 46; Layout.maximumWidth: 46; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight }
                                LabelText { text: project.github; color: window.textMuted; font.pixelSize: 10; Layout.preferredWidth: 48; Layout.maximumWidth: 48; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight }
                                LabelText { text: project.state; color: window.stateColor(project.stateKey); font.pixelSize: 10; font.bold: true; Layout.preferredWidth: registryPanel.stateWidth; Layout.maximumWidth: registryPanel.stateWidth; elide: Text.ElideRight }
                            }
                        }
                    }
                    Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 72; radius: 9; color: window.panelAlt
                        LabelText { anchors.fill: parent; anchors.margins: 11; text: backend.selectedNotes(); color: window.textMuted; font.pixelSize: 10; wrapMode: Text.WordWrap; elide: Text.ElideRight }
                    }
                }
            }

            SectionPanel {
                Layout.preferredWidth: Math.max(237, Math.min(305, window.width * 0.185))
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent; anchors.margins: 18; spacing: 11
                    LabelText { text: ui("safe_update_title"); font.pixelSize: 18; font.bold: true }
                    LabelText { text: ui("safe_update_hint"); color: window.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                    ColumnLayout {
                        visible: !backend.operationVisible
                        Layout.fillWidth: true
                        Layout.preferredHeight: visible ? implicitHeight : 0
                        spacing: 9
                        LabelText { text: ui("selected_project_caption"); color: window.textMuted; font.pixelSize: 11; font.bold: true; font.letterSpacing: 1 }
                        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 55; radius: 10; color: window.panelAlt; border.width: 1; border.color: window.border
                            LabelText { anchors.fill: parent; anchors.margins: 12; text: backend.selectedProject; font.pixelSize: 12; font.bold: true; wrapMode: Text.WrapAnywhere; verticalAlignment: Text.AlignVCenter }
                        }
                        GameButton { text: ui("install_button"); enabled: !backend.busy && backend.canInstall; Layout.fillWidth: true; accent: window.blue; onClicked: { confirmDialog.batch = false; confirmDialog.action = "install"; confirmDialog.open() } }
                        GameButton { text: ui("update_button"); enabled: !backend.busy && backend.canUpdate; Layout.fillWidth: true; accent: window.green; onClicked: { confirmDialog.batch = false; confirmDialog.action = "update"; confirmDialog.open() } }
                        GameCheck { id: skipBuild; text: ui("skip_build_checkbox"); Layout.fillWidth: true }
                        LabelText { text: backend.backupsSummary; visible: text !== ""; color: window.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                        GameButton { text: ui("restore_button"); enabled: !backend.busy && backend.canRestore; Layout.fillWidth: true; accent: window.amber; onClicked: { confirmDialog.batch = false; confirmDialog.action = "restore"; confirmDialog.open() } }
                        GameButton { text: ui("clean_copies_button"); enabled: !backend.busy && backend.canRestore; Layout.fillWidth: true; accent: "#5E656E"; onClicked: { confirmDialog.batch = false; confirmDialog.action = "clean"; confirmDialog.open() } }
                        GameButton { text: ui("open_github_button"); enabled: backend.selectedProject !== ui("selected_project_none"); Layout.fillWidth: true; accent: "#94000C"; onClicked: backend.openSelectedGithub() }
                        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: window.border }
                        LabelText { text: ui("batch_actions_title"); color: window.textMuted; font.pixelSize: 11; font.bold: true; font.letterSpacing: 1 }
                        GameButton { text: ui("install_all_button").replace("{count}", String(backend.missingCount)); enabled: !backend.busy && backend.canInstallAll; Layout.fillWidth: true; accent: "#94000C"; onClicked: { confirmDialog.batch = true; confirmDialog.action = "install"; confirmDialog.open() } }
                        GameButton { text: ui("update_all_button").replace("{count}", String(backend.updateCount)); enabled: !backend.busy && backend.canUpdateAll; Layout.fillWidth: true; accent: "#D8DDE4"; onClicked: { confirmDialog.batch = true; confirmDialog.action = "update"; confirmDialog.open() } }
                    }
                    ColumnLayout {
                        visible: backend.operationVisible
                        Layout.fillWidth: true
                        Layout.preferredHeight: visible ? implicitHeight : 0
                        spacing: 9
                        LabelText { text: backend.operationHeading; font.pixelSize: 12; font.bold: true; font.letterSpacing: 1; Layout.fillWidth: true; elide: Text.ElideRight }
                        Rectangle {
                            Layout.fillWidth: true; Layout.preferredHeight: 10; radius: 5; color: "#16171A"; border.width: 1; border.color: "#94000C"
                            Rectangle {
                                width: parent.width * backend.operationProgress / 100
                                height: parent.height; radius: 5; color: backend.busy ? window.cyan : (backend.operationProgress === 100 ? window.green : "#3A3E45")
                                Behavior on width { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
                            }
                        }
                        LabelText { text: String(backend.operationProgress) + "%  " + backend.operationDetail; color: window.textMuted; font.pixelSize: 10; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                        Repeater {
                            model: backend.operationSteps
                            delegate: RowLayout {
                                required property var modelData
                                Layout.fillWidth: true; spacing: 8
                                Rectangle { Layout.preferredWidth: 15; Layout.preferredHeight: 15; radius: 8; color: window.checkpointColor(modelData.state); border.width: 1; border.color: Qt.lighter(window.checkpointColor(modelData.state), 1.2)
                                    LabelText { anchors.centerIn: parent; text: modelData.state === "done" ? "✓" : (modelData.state === "failed" ? "!" : (modelData.state === "active" ? "›" : "")); color: "#0B0B0D"; font.pixelSize: 11; font.bold: true }
                                }
                                LabelText { text: modelData.label; color: modelData.state === "pending" ? window.textMuted : window.textPrimary; font.pixelSize: 10; Layout.fillWidth: true; elide: Text.ElideRight }
                            }
                        }
                    }
                    Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: window.border }
                    LabelText { text: ui("safety_title"); font.pixelSize: 12; font.bold: true; font.letterSpacing: 1 }
                    LabelText { text: ui("safety_summary"); color: window.textMuted; font.pixelSize: 10; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                    Item { Layout.fillHeight: true }
                }
            }

            // Real user request: the activity log (with its own copy
            // button) used to live crammed at the bottom of Safe Update,
            // squeezed into whatever height was left under the action
            // buttons/checkpoints/safety notice above it - genuinely hard
            // to read a real failure's last few lines while also seeing
            // the current operation's own checkpoints. Now its own frame,
            // full-height, to the right of Safe Update - Project Registry
            // (the only Layout.fillWidth panel in this row) gives up the
            // space for it automatically.
            SectionPanel {
                Layout.preferredWidth: Math.max(243, Math.min(340, window.width * 0.19))
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent; anchors.margins: 18; spacing: 10
                    RowLayout {
                        Layout.fillWidth: true
                        LabelText { text: ui("activity_log_title"); font.pixelSize: 18; font.bold: true; Layout.fillWidth: true }
                        Rectangle {
                            id: copyIconButton
                            property bool copied: false
                            Layout.preferredWidth: 36
                            Layout.preferredHeight: 32
                            radius: 8
                            color: copyIconMouse.containsMouse ? "#202227" : "#202227"
                            border.width: 1
                            border.color: copyIconButton.copied ? "#D8DDE4" : "#94000C"
                            // the icon of "copy": two sheets, one in front of the other
                            Item {
                                anchors.centerIn: parent
                                width: 18; height: 18
                                Rectangle { x: 6; y: 0; width: 11; height: 12; radius: 2; color: "transparent"; border.width: 1.6; border.color: copyIconButton.copied ? "#D8DDE4" : "#D8DDE4" }
                                Rectangle { x: 1; y: 5; width: 11; height: 12; radius: 2; color: copyIconMouse.containsMouse ? "#202227" : "#202227"; border.width: 1.6; border.color: copyIconButton.copied ? "#D8DDE4" : "#D8DDE4" }
                            }
                            Timer { id: copiedTimer; interval: 1400; onTriggered: copyIconButton.copied = false }
                            MouseArea {
                                id: copyIconMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: { activityLogArea.selectAll(); activityLogArea.copy(); activityLogArea.deselect(); copyIconButton.copied = true; copiedTimer.restart() }
                            }
                            ToolTip.visible: copyIconMouse.containsMouse && ToolTip.text !== ""
                            ToolTip.text: ui("copy_log_button")
                        }
                    }
                    // A real, selectable/copyable, unbounded log - real user
                    // feedback (see a sibling project's own identical
                    // fix): the previous ListView only ever showed
                    // backend.activity's own last-8-lines window and
                    // couldn't be selected or copy-pasted at all, so a real
                    // failure already scrolled past 8 more log lines had no
                    // way out of this window. backend.fullActivity is the
                    // same real data, unbounded; every line is also
                    // mirrored to a real log FILE on disk (see qt_gui.py's
                    // own LOGS_DIR), shown below.
                    Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; color: "#16171A"; radius: 9; border.width: 1; border.color: "#94000C"
                        ScrollView {
                            anchors.fill: parent
                            anchors.margins: 10
                            clip: true
                            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                            TextArea {
                                id: activityLogArea
                                text: backend.fullActivity.map(function(line) { return "› " + line }).join("\n")
                                readOnly: true
                                selectByMouse: true
                                wrapMode: TextArea.Wrap
                                color: "#D8DDE4"
                                selectionColor: window.cyan
                                font.family: "Cascadia Mono"
                                font.pixelSize: 10
                                background: null
                                onTextChanged: cursorPosition = length
                            }
                        }
                    }
                    LabelText { text: ui("log_file_prefix") + " " + backend.logFilePath; color: window.textMuted; font.pixelSize: 9; wrapMode: Text.WrapAnywhere; Layout.fillWidth: true; elide: Text.ElideMiddle }
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true; Layout.preferredHeight: 35; radius: 8; color: "#16171A"; border.width: 1; border.color: "#202227"
            RowLayout { anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12
                LabelText { text: ui("status_caption"); color: window.cyan; font.pixelSize: 10; font.bold: true; font.letterSpacing: 1 }
                LabelText { text: backend.status; color: window.textMuted; font.pixelSize: 10; Layout.fillWidth: true; elide: Text.ElideRight }
                BusyIndicator { running: backend.busy; visible: running; Layout.preferredWidth: 22; Layout.preferredHeight: 22 }
            }
        }
    }
}
